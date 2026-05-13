#!/usr/bin/env python3
"""
Unity / OpenUPM Package Downloader with Proxy Support
Usage: python unity_pkg_dl.py
"""

import json
import os
import sys
import urllib.error
import urllib.request
from typing import Dict, List, Optional, Tuple

# ANSI color codes
COLORS = {
    "reset": "\033[0m",
    "bold": "\033[1m",
    "red": "\033[91m",
    "green": "\033[92m",
    "yellow": "\033[93m",
    "blue": "\033[94m",
    "cyan": "\033[96m",
}

current_proxy = None
repository_url = "https://packages.unity.com"   # default


def colorize(text: str, color: str) -> str:
    """Wrap text with ANSI color codes."""
    return f"{COLORS.get(color, '')}{text}{COLORS['reset']}"


def print_error(msg: str) -> None:
    print(colorize(f"[ERROR] {msg}", "red"))


def print_success(msg: str) -> None:
    print(colorize(f"[OK] {msg}", "green"))


def print_info(msg: str) -> None:
    print(colorize(msg, "cyan"))


def print_warning(msg: str) -> None:
    print(colorize(f"[WARN] {msg}", "yellow"))


def configure_proxy() -> None:
    """Interactive proxy configuration."""
    global current_proxy
    print(colorize("\n--- Proxy Configuration ---", "bold"))
    print("Enter proxy address in the format: host:port  (e.g. 127.0.0.1:1080)")
    print("Leave empty and press Enter to remove any proxy and use direct connection.")
    proxy_input = input(colorize("Proxy: ", "cyan")).strip()
    if not proxy_input:
        current_proxy = None
        opener = urllib.request.build_opener()
        urllib.request.install_opener(opener)
        print_success("Proxy cleared. Using direct connection.")
    else:
        proxy_dict = {"http": proxy_input, "https": proxy_input}
        proxy_handler = urllib.request.ProxyHandler(proxy_dict)
        opener = urllib.request.build_opener(proxy_handler)
        urllib.request.install_opener(opener)
        current_proxy = proxy_input
        print_success(f"Proxy set to {proxy_input}")


def select_repository() -> None:
    """Let user choose repository from a list or enter custom URL."""
    global repository_url
    print(colorize("\n--- Repository Selection ---", "bold"))
    print("1. Unity Official Registry (https://packages.unity.com)")
    print("2. OpenUPM (https://package.openupm.com)")
    print("3. Enter custom repository URL")

    while True:
        choice = input(colorize("Select (1-3): ", "cyan")).strip()
        if choice == "1":
            repository_url = "https://packages.unity.com"
            break
        elif choice == "2":
            repository_url = "https://package.openupm.com"
            break
        elif choice == "3":
            custom = input(colorize("Enter full repository URL (e.g. https://my-registry.com): ", "cyan")).strip()
            if custom:
                # Remove trailing slash if present
                repository_url = custom.rstrip("/")
                break
            else:
                print_error("URL cannot be empty.")
        else:
            print_error("Invalid choice. Please enter 1, 2, or 3.")

    print_success(f"Repository set to {repository_url}")


def fetch_package_data(package_name: str) -> Optional[Dict]:
    """
    Fetch JSON metadata from the selected repository.
    Returns parsed dict or None on failure.
    """
    url = f"{repository_url}/{package_name}"
    try:
        with urllib.request.urlopen(url) as response:
            data = json.loads(response.read().decode("utf-8"))
            return data
    except urllib.error.HTTPError as e:
        if e.code == 404:
            print_error(f"Package '{package_name}' not found in {repository_url}.")
        else:
            print_error(f"HTTP error {e.code}: {e.reason}")
    except urllib.error.URLError as e:
        print_error(f"Network error: {e.reason}")
    except json.JSONDecodeError:
        print_error("Invalid JSON response from server.")
    return None


def get_latest_version(data: Dict) -> str:
    """Extract latest version from dist-tags or fallback to highest version."""
    if "dist-tags" in data and "latest" in data["dist-tags"]:
        return data["dist-tags"]["latest"]
    # Fallback: return the last version key (assuming order is preserved in Python 3.7+)
    versions = data.get("versions", {})
    if versions:
        return max(versions.keys())  # lexical sort works for semver
    return "unknown"


def list_versions(data: Dict) -> List[str]:
    """Return sorted list of version strings (excluding metadata like 'latest')."""
    versions = list(data.get("versions", {}).keys())
    # Sort by semantic version if possible (simple splitting)
    return sorted(versions, key=lambda v: [int(x) for x in v.replace("-", ".").split(".") if x.isdigit()], reverse=True)


def show_package_info(data: Dict) -> None:
    """Print high‑level info about the package."""
    latest = get_latest_version(data)
    pkg_info = data.get("versions", {}).get(latest, {})
    display_name = pkg_info.get("displayName", "N/A")
    description = pkg_info.get("description", "No description available.")
    print_info(f"\nPackage: {data.get('name', 'unknown')}")
    print_info(f"Display Name: {display_name}")
    print_info(f"Latest version: {latest}")
    print_info(f"Description: {description}")
    print_info("")


def show_version_details(data: Dict, version: str) -> None:
    """Print details for a specific version (dependencies, changelog snippet)."""
    ver_data = data.get("versions", {}).get(version)
    if not ver_data:
        print_error(f"Version '{version}' not found.")
        return

    print_info(f"\n--- Details for {version} ---")
    print_info(f"Unity version required: {ver_data.get('unity', 'Not specified')}")
    deps = ver_data.get("dependencies", {})
    if deps:
        print_info("Dependencies:")
        for dep, dep_ver in deps.items():
            print(f"  {dep} {dep_ver}")
    else:
        print_info("No dependencies.")

    changelog = ver_data.get("_upm", {}).get("changelog")
    if changelog:
        # Show first 3 lines or first 300 chars to keep it concise
        lines = changelog.strip().split("\n")[:4]
        snippet = "\n  ".join(lines)
        if len(changelog) > 300:
            snippet = snippet[:300] + "..."
        print_info(f"Changelog snippet:\n  {snippet}")
    print_info("")


def download_tarball(tarball_url: str, filename: str) -> bool:
    """Download using the configured opener (proxy already set)."""
    try:
        print_info(f"Downloading from: {tarball_url}")
        with urllib.request.urlopen(tarball_url) as response:
            total_size = int(response.headers.get("Content-Length", 0))
            downloaded = 0
            chunk_size = 8192
            with open(filename, "wb") as out_file:
                while True:
                    chunk = response.read(chunk_size)
                    if not chunk:
                        break
                    out_file.write(chunk)
                    downloaded += len(chunk)
                    if total_size > 0:
                        percent = (downloaded / total_size) * 100
                        sys.stdout.write(f"\rProgress: {percent:.1f}% ({downloaded}/{total_size} bytes)")
                        sys.stdout.flush()
            sys.stdout.write("\n")
        return True
    except Exception as e:
        print_error(f"Download failed: {e}")
        # Remove incomplete file
        if os.path.exists(filename):
            os.remove(filename)
        return False


def select_version_interactive(versions: List[str]) -> Optional[str]:
    """Show a numbered menu of versions and let the user pick one."""
    if not versions:
        print_error("No versions available.")
        return None

    print(colorize("\nAvailable versions:", "blue"))
    for i, ver in enumerate(versions, 1):
        print(f"  {i}. {ver}")
    print("  0. Cancel")

    while True:
        try:
            choice = input(colorize("Select version number: ", "cyan")).strip()
            if choice == "0":
                return None
            idx = int(choice) - 1
            if 0 <= idx < len(versions):
                return versions[idx]
            else:
                print_error(f"Invalid number. Please enter 1..{len(versions)} or 0.")
        except ValueError:
            print_error("Please enter a number.")


def package_menu(package_name: str, data: Dict) -> None:
    versions = list_versions(data)
    latest = get_latest_version(data)

    while True:
        print(colorize(f"\n--- Package: {package_name} ---", "bold"))
        print(colorize(f"Latest version: {latest}", "green"))
        print("1. Show full package info")
        print("2. List all versions")
        print("3. Select version to download")
        print("4. Back to main (change package or repository)")

        choice = input(colorize("Choose an option: ", "cyan")).strip()
        if choice == "1":
            show_package_info(data)
        elif choice == "2":
            print(colorize("\nAll versions:", "blue"))
            for ver in versions:
                print(f"  {ver}")
        elif choice == "3":
            selected = select_version_interactive(versions)
            if selected:
                ver_data = data["versions"].get(selected)
                if ver_data and "dist" in ver_data and "tarball" in ver_data["dist"]:
                    tarball_url = ver_data["dist"]["tarball"]
                    show_details = input(colorize("Show version details before downloading? (y/n): ", "cyan")).strip().lower()
                    if show_details == "y":
                        show_version_details(data, selected)
                    confirm = input(colorize(f"Download {package_name} version {selected}? (y/n): ", "cyan")).strip().lower()
                    if confirm == "y":
                        safe_name = package_name.replace("/", "_")
                        filename = f"{safe_name}-{selected}.tgz"
                        print_info(f"Saving to: {os.path.abspath(filename)}")
                        if download_tarball(tarball_url, filename):
                            print_success(f"Downloaded {filename}")
                        else:
                            print_error("Download failed.")
                else:
                    print_error(f"No tarball URL found for version {selected}")
        elif choice == "4":
            break
        else:
            print_error("Invalid option.")


def main() -> None:
    print(colorize("\n=== Universal Package Downloader ===", "bold"))
    print(colorize("Supports Unity, OpenUPM, and custom npm‑style registries", "cyan"))

    # 1. Proxy configuration
    configure_proxy()

    while True:
        # 2. Repository selection (allow changing later)
        select_repository()

        # 3. Package name loop
        while True:
            pkg_name = input(colorize("\nPackage name (or 'back' to change repo, 'exit' to quit): ", "cyan")).strip()
            if not pkg_name:
                continue
            if pkg_name.lower() == "exit":
                print_info("Goodbye!")
                return
            if pkg_name.lower() == "back":
                break   # go back to repository selection

            print_info(f"Fetching data from {repository_url} for '{pkg_name}'...")
            data = fetch_package_data(pkg_name)
            if data:
                package_menu(pkg_name, data)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n" + colorize("Interrupted by user.", "yellow"))
        sys.exit(0)