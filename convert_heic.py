"""
ConvertHEIC2JPG - Conversor de imagens HEIC para JPG
Autor: Allen (GitHub Copilot)
Versão: 1.0.0

Interface gráfica (tkinter) para converter imagens .HEIC (iPhone/iOS)
para o formato .JPG, com suporte a progresso, tratamento de erros e log.
"""

import os
import sys
import ctypes
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from pathlib import Path
from datetime import datetime

# Habilita DPI awareness no Windows para evitar janela cortada em telas de alta resolução
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

# ---------------------------------------------------------------------------
# Registro do codec HEIF no Pillow
# ---------------------------------------------------------------------------
try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
    HEIF_AVAILABLE = True
except ImportError:
    HEIF_AVAILABLE = False

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


# ---------------------------------------------------------------------------
# Lógica de conversão
# ---------------------------------------------------------------------------

def find_heic_files(folder: Path) -> list[Path]:
    """Retorna todos os arquivos .HEIC / .heic dentro de *folder* (não recursivo)."""
    extensions = {".heic", ".HEIC"}
    return [p for p in folder.iterdir() if p.is_file() and p.suffix in extensions]


def convert_file(src: Path, dest_folder: Path) -> tuple[bool, str]:
    """
    Converte um único arquivo HEIC para JPG.

    Returns:
        (True, dest_path_str)  em caso de sucesso
        (False, error_message) em caso de falha
    """
    dest_path = dest_folder / (src.stem + ".jpg")
    try:
        with Image.open(src) as img:
            # Garante modo RGB (sem canal alfa) — necessário para salvar como JPEG
            if img.mode in ("RGBA", "P", "LA"):
                img = img.convert("RGB")
            elif img.mode != "RGB":
                img = img.convert("RGB")
            img.save(dest_path, "JPEG", quality=95, optimize=True)
        return True, str(dest_path)
    except PermissionError:
        return False, f"Permissão negada: {src.name}"
    except FileNotFoundError:
        return False, f"Arquivo não encontrado: {src.name}"
    except Exception as exc:  # noqa: BLE001
        return False, f"{src.name}: {exc}"


# ---------------------------------------------------------------------------
# Interface Gráfica
# ---------------------------------------------------------------------------

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ConvertHEIC2JPG")
        self.resizable(True, True)
        self.minsize(660, 540)
        self._center_window(720, 580)

        self._src_var = tk.StringVar()
        self._dst_var = tk.StringVar()
        self._running = False

        self._build_ui()
        self._check_dependencies()

    # ------------------------------------------------------------------
    # Construção da UI
    # ------------------------------------------------------------------

    def _build_ui(self):
        pad = {"padx": 10, "pady": 6}

        # --- Cabeçalho ---
        header = tk.Frame(self, bg="#2c3e50")
        header.pack(fill="x")
        tk.Label(
            header,
            text="🖼  ConvertHEIC2JPG",
            font=("Segoe UI", 16, "bold"),
            fg="white",
            bg="#2c3e50",
            pady=14,
        ).pack()
        tk.Label(
            header,
            text="Converta imagens HEIC (iPhone) para JPG com facilidade",
            font=("Segoe UI", 9),
            fg="#bdc3c7",
            bg="#2c3e50",
            pady=4,
        ).pack()

        # --- Seleção de pastas ---
        frame_dirs = ttk.LabelFrame(self, text="Pastas", padding=10)
        frame_dirs.pack(fill="x", **pad)

        # Origem
        tk.Label(frame_dirs, text="Pasta de origem (HEIC):").grid(
            row=0, column=0, sticky="w", pady=4
        )
        ttk.Entry(frame_dirs, textvariable=self._src_var, width=50).grid(
            row=0, column=1, padx=6, pady=4
        )
        ttk.Button(
            frame_dirs, text="Procurar…", command=self._browse_src
        ).grid(row=0, column=2, pady=4)

        # Destino
        tk.Label(frame_dirs, text="Pasta de destino (JPG):").grid(
            row=1, column=0, sticky="w", pady=4
        )
        ttk.Entry(frame_dirs, textvariable=self._dst_var, width=50).grid(
            row=1, column=1, padx=6, pady=4
        )
        ttk.Button(
            frame_dirs, text="Procurar…", command=self._browse_dst
        ).grid(row=1, column=2, pady=4)

        # --- Progresso ---
        frame_prog = ttk.LabelFrame(self, text="Progresso", padding=10)
        frame_prog.pack(fill="x", **pad)

        self._progress_label = tk.Label(
            frame_prog, text="Aguardando início…", font=("Segoe UI", 9)
        )
        self._progress_label.pack(anchor="w")

        self._progress_bar = ttk.Progressbar(
            frame_prog, mode="determinate", length=590
        )
        self._progress_bar.pack(fill="x", pady=6)

        # --- Botões de ação (empacotado ANTES do log para garantir visibilidade) ---
        frame_btns = tk.Frame(self)
        frame_btns.pack(side="bottom", pady=8)

        self._btn_convert = ttk.Button(
            frame_btns,
            text="▶  Converter",
            command=self._start_conversion,
            style="Accent.TButton",
            width=18,
        )
        self._btn_convert.pack(side="left", padx=6)

        ttk.Button(
            frame_btns, text="🗑  Limpar log", command=self._clear_log, width=14
        ).pack(side="left", padx=6)

        ttk.Button(
            frame_btns, text="✖  Sair", command=self.destroy, width=10
        ).pack(side="left", padx=6)

        # --- Log ---
        frame_log = ttk.LabelFrame(self, text="Log de execução", padding=10)
        frame_log.pack(fill="both", expand=True, **pad)

        self._log = scrolledtext.ScrolledText(
            frame_log,
            height=6,
            state="disabled",
            font=("Consolas", 9),
            bg="#1e1e1e",
            fg="#d4d4d4",
            insertbackground="white",
        )
        self._log.pack(fill="both", expand=True)

    # ------------------------------------------------------------------
    # Verificação de dependências
    # ------------------------------------------------------------------

    def _check_dependencies(self):
        if not PIL_AVAILABLE:
            messagebox.showerror(
                "Dependência ausente",
                "A biblioteca 'Pillow' não está instalada.\n\n"
                "Execute:\n  pip install pillow pillow-heif",
            )
            self._btn_convert.state(["disabled"])
            return

        if not HEIF_AVAILABLE:
            messagebox.showerror(
                "Dependência ausente",
                "A biblioteca 'pillow-heif' não está instalada.\n\n"
                "Execute:\n  pip install pillow-heif",
            )
            self._btn_convert.state(["disabled"])
            return

        self._log_write("✅ Dependências carregadas com sucesso (Pillow + pillow-heif).")

    # ------------------------------------------------------------------
    # Diálogos de seleção de pasta
    # ------------------------------------------------------------------

    def _browse_src(self):
        folder = filedialog.askdirectory(title="Selecione a pasta com arquivos HEIC")
        if folder:
            self._src_var.set(folder)

    def _browse_dst(self):
        folder = filedialog.askdirectory(title="Selecione a pasta de destino para JPG")
        if folder:
            self._dst_var.set(folder)

    # ------------------------------------------------------------------
    # Conversão (executada em thread separada para não travar a UI)
    # ------------------------------------------------------------------

    def _start_conversion(self):
        if self._running:
            return

        src_str = self._src_var.get().strip()
        dst_str = self._dst_var.get().strip()

        if not src_str:
            messagebox.showwarning("Atenção", "Selecione a pasta de origem.")
            return
        if not dst_str:
            messagebox.showwarning("Atenção", "Selecione a pasta de destino.")
            return

        src = Path(src_str)
        dst = Path(dst_str)

        if not src.exists() or not src.is_dir():
            messagebox.showerror("Erro", f"Pasta de origem inválida:\n{src}")
            return

        # Cria pasta de destino se não existir
        try:
            dst.mkdir(parents=True, exist_ok=True)
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Erro", f"Não foi possível criar a pasta de destino:\n{exc}")
            return

        heic_files = find_heic_files(src)
        if not heic_files:
            messagebox.showinfo("Informação", "Nenhum arquivo .HEIC encontrado na pasta selecionada.")
            return

        self._running = True
        self._btn_convert.state(["disabled"])
        thread = threading.Thread(
            target=self._conversion_worker,
            args=(heic_files, dst),
            daemon=True,
        )
        thread.start()

    def _conversion_worker(self, files: list[Path], dest: Path):
        total = len(files)
        success = 0
        failures: list[str] = []

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._log_write(f"\n{'═' * 60}")
        self._log_write(f"🚀 Iniciando conversão — {timestamp}")
        self._log_write(f"   Arquivos encontrados: {total}")
        self._log_write(f"   Destino: {dest}")
        self._log_write(f"{'─' * 60}")

        self._update_progress(0, total, "Iniciando…")

        for idx, src_file in enumerate(files, start=1):
            self._update_progress(idx - 1, total, f"Convertendo {src_file.name}…")
            ok, info = convert_file(src_file, dest)
            if ok:
                success += 1
                self._log_write(f"  ✅ [{idx:>{len(str(total))}}/{total}] {src_file.name}")
            else:
                failures.append(info)
                self._log_write(f"  ❌ [{idx:>{len(str(total))}}/{total}] {info}")

        # Finalização
        self._update_progress(total, total, "Concluído!")
        self._log_write(f"{'═' * 60}")
        self._log_write(
            f"✔ Concluído: {success}/{total} arquivo(s) convertido(s) com sucesso."
        )
        if failures:
            self._log_write(f"✖ Falhas ({len(failures)}):")
            for f in failures:
                self._log_write(f"   • {f}")

        self._running = False
        self.after(0, lambda: self._btn_convert.state(["!disabled"]))

        # Resumo em messagebox
        msg = f"{success} de {total} arquivo(s) convertido(s) com sucesso."
        if failures:
            msg += f"\n\n{len(failures)} erro(s) — verifique o log para detalhes."
            self.after(0, lambda: messagebox.showwarning("Conversão finalizada", msg))
        else:
            self.after(0, lambda: messagebox.showinfo("Conversão finalizada", msg))

    # ------------------------------------------------------------------
    # Helpers de UI
    # ------------------------------------------------------------------

    def _update_progress(self, current: int, total: int, label: str):
        pct = int((current / total) * 100) if total > 0 else 0

        def _update():
            self._progress_bar["value"] = pct
            self._progress_label.config(text=f"{label}  ({current}/{total} — {pct}%)")

        self.after(0, _update)

    def _log_write(self, text: str):
        def _write():
            self._log.config(state="normal")
            self._log.insert("end", text + "\n")
            self._log.see("end")
            self._log.config(state="disabled")

        self.after(0, _write)

    def _clear_log(self):
        self._log.config(state="normal")
        self._log.delete("1.0", "end")
        self._log.config(state="disabled")
        self._progress_bar["value"] = 0
        self._progress_label.config(text="Aguardando início…")

    def _center_window(self, width: int, height: int):
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x = (sw - width) // 2
        y = (sh - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")


# ---------------------------------------------------------------------------
# Entry-point
# ---------------------------------------------------------------------------

def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
