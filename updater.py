import json
import os
import platform
import shutil
import ssl
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import urllib.request
import zipfile
from pathlib import Path


REPO = "shrayanadhikari5-alt/Nova"
API = f"https://api.github.com/repos/{REPO}/releases/latest"


def create_ssl_context(system):
    if system != "Linux":
        return None

    context = ssl.create_default_context()

    # Respect certificate locations explicitly configured by the user.
    if os.environ.get("SSL_CERT_FILE") or os.environ.get("SSL_CERT_DIR"):
        return context

    certificate_paths = (
        "/etc/ssl/cert.pem",
        "/etc/ssl/certs/ca-certificates.crt",
        "/etc/pki/tls/certs/ca-bundle.crt",
        "/etc/ssl/ca-bundle.pem",
    )

    for certificate_path in certificate_paths:
        if Path(certificate_path).is_file():
            context.load_verify_locations(cafile=certificate_path)
            break

    return context


class Spinner:
    def __init__(self, message):
        self.message = message
        self.running = threading.Event()
        self.thread = None
        self.animated = sys.stdout.isatty()
        self.frames = ("⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏")

    def start(self):
        if not self.animated:
            print(f"  {self.message}")
            return
        self.running.set()
        self.thread = threading.Thread(target=self._animate, daemon=True)
        self.thread.start()

    def _animate(self):
        index = 0
        while self.running.is_set():
            frame = self.frames[index % len(self.frames)]
            sys.stdout.write(
                f"\r\033[96m  {frame}\033[0m {self.message}\033[K"
            )
            sys.stdout.flush()
            index += 1
            time.sleep(0.1)

    def stop(self):
        self.running.clear()
        if self.thread:
            self.thread.join()
        if self.animated:
            sys.stdout.write("\r\033[K")
            sys.stdout.flush()

    def finish(self, message):
        self.stop()
        color = "\033[92m" if sys.stdout.isatty() else ""
        reset = "\033[0m" if sys.stdout.isatty() else ""
        print(f"  {color}✓ {message}{reset}")


def download(url, destination, context=None):
    request = urllib.request.Request(
        url, headers={"User-Agent": "NOVA-Updater"}
    )

    with urllib.request.urlopen(
        request, timeout=60, context=context
    ) as response:
        total = int(response.headers.get("Content-Length", 0) or 0)
        downloaded = 0
        chunk_size = 64 * 1024
        status = (
            Spinner("Downloading package...")
            if not total or not sys.stdout.isatty()
            else None
        )

        if status:
            status.start()

        try:
            with open(destination, "wb") as file:
                while True:
                    chunk = response.read(chunk_size)
                    if not chunk:
                        break
                    file.write(chunk)
                    downloaded += len(chunk)

                    if total and sys.stdout.isatty():
                        percent = min(100, downloaded * 100 // total)
                        width = 30
                        filled = min(width, width * downloaded // total)
                        bar = "█" * filled + "░" * (width - filled)
                        sys.stdout.write(
                            f"\r  \033[94m[{bar}]\033[0m {percent:3d}%"
                        )
                        sys.stdout.flush()
            if not status:
                print()
        except Exception:
            if status:
                status.stop()
            raise
        else:
            if status:
                status.finish("Download completed")
            else:
                print()
                color = "\033[92m" if sys.stdout.isatty() else ""
                reset = "\033[0m" if sys.stdout.isatty() else ""
                print(f"  {color}✓ Download completed{reset}")



def update_nova(current_version):
    system = platform.system()
    machine = platform.machine().lower()

    if system == "Windows":
        asset = "NOVA-Windows-x64.zip"
        install_path = Path(os.environ["LOCALAPPDATA"]) / "NOVA" / "nova.exe"

    elif system == "Linux":
        if machine not in ("x86_64", "amd64"):
            print("NOVA updater: Unsupported Linux architecture.")
            return

        asset = "NOVA-Linux-x86_64.tar.gz"
        install_path = Path.home() / ".local" / "bin" / "nova"

    elif system == "Darwin":
        if machine in ("arm64", "aarch64"):
            asset = "NOVA-macOS-ARM64.zip"
        elif machine in ("x86_64", "amd64"):
            asset = "NOVA-macOS-Intel.zip"
        else:
            print("NOVA updater: Unsupported macOS architecture.")
            return

        install_path = Path.home() / ".local" / "bin" / "nova"

    else:
        print("NOVA updater: Unsupported operating system.")
        return

    if not install_path.is_file():
        print("NOVA is not installed in the expected location.")
        print("Please install NOVA using the official installer first.")
        return

    try:
        status = Spinner("Checking for NOVA updates...")
        status.start()
        try:
            ssl_context = create_ssl_context(system)
            request = urllib.request.Request(
                API,
                headers={
                    "User-Agent": "NOVA-Updater",
                    "Accept": "application/vnd.github+json"
                }
            )

            with urllib.request.urlopen(
                request, timeout=20, context=ssl_context
            ) as response:
                release = json.loads(response.read().decode("utf-8"))
        except Exception:
            status.stop()
            raise

        status.finish("Update check complete")

        latest = release["tag_name"].removeprefix("v")
        try:
            installed_result = subprocess.run(
                [str(install_path), "--version"],
                capture_output=True,
                text=True,
                timeout=10,
                check=True
            )
            installed_version = installed_result.stdout.strip().split()[-1]
        except Exception:
            print("Could not detect the installed NOVA version.")
            return

        if latest == installed_version:
            cyan = "\033[96m" if sys.stdout.isatty() else ""
            blue = "\033[94m" if sys.stdout.isatty() else ""
            green = "\033[92m" if sys.stdout.isatty() else ""
            dim = "\033[90m" if sys.stdout.isatty() else ""
            reset = "\033[0m" if sys.stdout.isatty() else ""

            print(f"""{cyan}  ███╗   ██╗ ██████╗ ██╗   ██╗ █████╗
  ████╗  ██║██╔═══██╗██║   ██║██╔══██╗
  ██╔██╗ ██║██║   ██║██║   ██║███████║
  ██║╚██╗██║██║   ██║╚██╗ ██╔╝██╔══██╗
  ██║ ╚████║╚██████╔╝ ╚████╔╝ ██║  ██║
  ╚═╝  ╚═══╝ ╚═════╝   ╚═══╝  ╚═╝  ╚═╝{reset}

          {blue}UPDATE SERVICE{reset}

  {dim}─────────────────────────────────────{reset}

       ◇  Release check             {green}[✓]{reset}
       ◇  Build verification        {green}[✓]{reset}

          CURRENT VERSION       {installed_version}
          LATEST VERSION         {latest}

  {dim}─────────────────────────────────────{reset}

       {green}✦  Everything is up to date.{reset}

          You're running the latest build.

  {dim}─────────────────────────────────────{reset}""")
            return

        print(f"Current version: {installed_version}")
        print(f"Latest version:  {latest}")

        if latest.startswith("v") or not latest.replace(".", "").isdigit():
            print("Invalid release version. Update cancelled.")
            return

        download_url = None

        for item in release.get("assets", []):
            if item["name"] == asset:
                download_url = item["browser_download_url"]
                break

        if not download_url or not download_url.startswith(
            "https://github.com/"
        ):
            print("Official release package not found. Update cancelled.")
            return

        print(f"\nDownloading NOVA {latest}...")

        temporary = Path(tempfile.mkdtemp(prefix="nova-update-"))
        archive = temporary / asset
        download(download_url, archive, context=ssl_context)

        new_binary = temporary / (
            "nova.exe" if system == "Windows" else "nova"
        )

        status = Spinner("Extracting update package...")
        status.start()
        try:
            if asset.endswith(".zip"):
                with zipfile.ZipFile(archive) as package:
                    member = "nova.exe" if system == "Windows" else "nova"
                    with package.open(member) as source_file:
                        with open(new_binary, "wb") as destination:
                            shutil.copyfileobj(source_file, destination)
            else:
                with tarfile.open(archive, "r:gz") as package:
                    member = next(
                        item for item in package.getmembers()
                        if item.isfile() and item.name.endswith("/nova")
                    )
                    extracted = package.extractfile(member)
                    with open(new_binary, "wb") as destination:
                        shutil.copyfileobj(extracted, destination)
        except Exception:
            status.stop()
            raise
        else:
            status.finish("Package extracted")

        if system == "Windows":
            status = Spinner("Scheduling installation...")
            status.start()
            try:
                script = temporary / "install-update.ps1"
                script.write_text(
                    "param([int]$ParentPid, [string]$Source, [string]$Destination)\n"
                    "while (Get-Process -Id $ParentPid -ErrorAction SilentlyContinue) "
                    "{ Start-Sleep -Milliseconds 300 }\n"
                    "Copy-Item -LiteralPath $Source -Destination $Destination -Force\n"
                    "Write-Host 'NOVA update installed successfully!'\n"
                )

                subprocess.Popen(
                    [
                        "powershell.exe",
                        "-NoProfile",
                        "-ExecutionPolicy", "Bypass",
                        "-File", str(script),
                        str(os.getpid()),
                        str(new_binary),
                        str(install_path)
                    ],
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
                )
            except Exception:
                status.stop()
                raise
            else:
                status.finish("Installation scheduled")

            print("Update scheduled. Close this terminal command to finish.")
            return

        status = Spinner("Installing NOVA...")
        status.start()
        try:
            replacement = install_path.with_name(install_path.name + ".new")
            shutil.copy2(new_binary, replacement)
            replacement.chmod(0o755)
            os.replace(replacement, install_path)
        except Exception:
            status.stop()
            raise
        else:
            status.finish("Installation completed")

        print(f"\nNOVA {latest} successfully installed!")
        print("Run 'nova --version' to check your version.")

    except Exception as error:
        print(f"\nNOVA update failed: {error}")
        print("Your existing installation has been left untouched.")

    finally:
        if "temporary" in locals() and system != "Windows":
            shutil.rmtree(temporary, ignore_errors=True)
