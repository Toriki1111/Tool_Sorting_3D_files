import os
import json
import shutil
import zipfile
import hashlib
from pathlib import Path
import trimesh
from rich.console import Console
from rich.table import Table

console = Console()

class AssetPipeline:
    def __init__(self, max_polygons: int = 10000000, max_file_size_mb: float = None):
        self.max_polygons = max_polygons
        self.max_file_size_mb = max_file_size_mb
        
        self.inspectable_3d_formats = {'.glb', '.gltf', '.obj', '.fbx'}
        # list WARNING files
        self.executable_formats = {'.exe', '.bat', '.msi', '.sh', '.vbs', '.ps1'}
        # Folder Schema
        self.folder_schema = {
            "Models": {
                ".glb", ".gltf", ".obj", ".fbx", ".usdz", ".usd", ".usda", ".usdc", 
                ".blend", ".max", ".ma", ".mb", ".hip", ".c4d", ".ztl", ".zpr", 
                ".ply", ".stl"
            },
            "Textures": {
                ".png", ".jpg", ".jpeg", ".tga", ".exr", ".hdr", ".tif", ".tiff", 
                ".gif", ".psd", ".bmp", ".dds"
            },
            "Materials": {".mtl", ".mat", ".sbsar", ".sbs"},
            "Animations": {".anim", ".bvh", ".abc"},
            "Audio": {".mp3", ".wav", ".ogg", ".flac", ".aac"},
            "Videos": {".mp4", ".mov", ".avi", ".webm", ".mkv"},
            "VFX_Shaders": {".shader", ".vfx", ".hlsl", ".glsl", ".py"},
            "Documents": {".pdf", ".txt", ".docx", ".md", ".json", ".xml", ".yaml"}
        }

    def _get_file_hash(self, file_path: Path) -> str:
        """Calculates MD5 hash of a file to detect duplicate assets."""
        hasher = hashlib.md5()
        with open(file_path, 'rb') as f:
            buf = f.read(65536)
            while len(buf) > 0:
                hasher.update(buf)
                buf = f.read(65536)
        return hasher.hexdigest()

    def organize_input(self, input_path: str, output_dir: str) -> Path:
        """Handles ZIP archives, directories, or standalone asset files and organizes them."""
        src_path = Path(input_path)
        target_folder = Path(output_dir) / src_path.stem
        if target_folder.exists():
            shutil.rmtree(target_folder)

        temp_extract = target_folder / "_temp_extract"

        console.print(f"\n[bold cyan]Processing input:[/bold cyan] {src_path.name}...")

        # Collecting inputs
        if src_path.is_file() and src_path.suffix.lower() == '.zip':
            with zipfile.ZipFile(src_path, 'r') as zip_ref:
                zip_ref.extractall(temp_extract)
            source_files = list(temp_extract.rglob("*"))
        elif src_path.is_dir():
            source_files = list(src_path.rglob("*"))
        elif src_path.is_file():
            source_files = [src_path]
        else:
            raise ValueError("Invalid input path specified!")

        moved_count = 0

        # Valid n sort files (only create folder while having avaible file)
        for file_path in source_files:
            if file_path.is_file() and "_temp_extract" not in file_path.parts:
                ext = file_path.suffix.lower()
                target_category = "Others"

                # Warning when have file executed
                if ext in self.executable_formats:
                    console.print(f"[bold red]Security Warning:[/bold red] Executable file detected ({file_path.name}). Moved to 'Others/'")
                # Category
                for category, extensions in self.folder_schema.items():
                    if ext in extensions:
                        target_category = category
                        break
                # --- LAZY CREATION: only create folder if have file ---
                destination_dir = target_folder / target_category
                destination_dir.mkdir(parents=True, exist_ok=True)
                destination = destination_dir / file_path.name
                # Copy/Move (overwrite old file)
                if src_path.suffix.lower() == '.zip':
                    shutil.move(str(file_path), str(destination))
                else:
                    shutil.copy2(str(file_path), str(destination))
                moved_count += 1

        # Dọn dẹp thư mục tạm ZIP
        if temp_extract.exists():
            shutil.rmtree(temp_extract)

        console.print(f"[bold green]Successfully organized {moved_count} item(s) to:[/bold green] {target_folder}")
        return target_folder

    def inspect_file(self, file_path: Path) -> dict:
        """Inspects assets against size and mesh quality standards."""
        file_size = round(os.path.getsize(file_path) / (1024 * 1024), 2)
        ext = file_path.suffix.lower()

        report = {
            "file_name": file_path.name,
            "format": ext,
            "file_size_mb": file_size,
            "face_count": 0,
            "vertex_count": 0,
            "animation_count": 0,
            "status": "PASS",
            "errors": []
        }

        # Rule 1: Check File Size
        if self.max_file_size_mb is not None and file_size > self.max_file_size_mb:
            report["status"] = "FAIL"
            report["errors"].append(f"Size ({file_size}MB) exceeds limit ({self.max_file_size_mb}MB)")

        # Rule 2: Inspect Mesh & Animation Data (Chỉ dành cho các định dạng 3D hỗ trợ bởi Trimesh)
        if ext in self.inspectable_3d_formats:
            try:
                loaded_data = trimesh.load(file_path, force='scene')
                # Validing Data: Xử lý an toàn cho cả Scene lẫn Single Mesh
                if isinstance(loaded_data, trimesh.Scene):
                    geometries = loaded_data.geometry.values()
                    scene = loaded_data
                else:
                    geometries = [loaded_data]
                    scene = None

                # Đếm tổng số Faces và Vertices
                total_faces = sum(len(m.faces) for m in geometries if isinstance(m, trimesh.Trimesh))
                total_verts = sum(len(m.vertices) for m in geometries if isinstance(m, trimesh.Trimesh))
                
                report["face_count"] = total_faces
                report["vertex_count"] = total_verts

                # Rule 3: Check Polycount Budget
                if total_faces > self.max_polygons:
                    report["status"] = "FAIL"
                    report["errors"].append(f"Polycount ({total_faces:,}) exceeds budget ({self.max_polygons:,})")

                # check Animation Tracks (dành cho .glb/.gltf)
                if scene and hasattr(scene, 'animation') and scene.animation is not None:
                    anim_tracks = len(getattr(scene.animation, 'tracks', []))
                    report["animation_count"] = anim_tracks

            except Exception as e:
                report["status"] = "FAIL"
                report["errors"].append(f"Mesh parsing error: {str(e)}")

        return report

    def run_pipeline(self, input_path: str, output_dir: str):
        """Runs full automated workflow: Unpack -> Organize -> Validate -> Report."""
        organized_folder = self.organize_input(input_path, output_dir)
        models_folder = organized_folder / "Models"

        results = []
        hashes = {}

        table = Table(title="📊 Asset Validation Audit")
        table.add_column("File Name", style="cyan")
        table.add_column("Format", style="magenta")
        table.add_column("Size (MB)", justify="right")
        table.add_column("Polygon Count", justify="right")
        table.add_column("Status", justify="center")
        table.add_column("Issues Detected", style="red")

        for file in models_folder.glob("*"):
            if file.is_file():
                res = self.inspect_file(file)

                # Check for Duplicate Files via MD5
                file_hash = self._get_file_hash(file)
                if file_hash in hashes:
                    res["status"] = "FAIL"
                    res["errors"].append(f"Duplicate asset of '{hashes[file_hash]}'")
                else:
                    hashes[file_hash] = file.name

                results.append(res)

                status_formatted = "[bold green]PASS[/bold green]" if res["status"] == "PASS" else "[bold red]FAIL[/bold red]"
                issues_text = "; ".join(res["errors"]) if res["errors"] else "None"

                table.add_row(
                    res["file_name"],
                    res["format"],
                    str(res["file_size_mb"]),
                    f"{res['face_count']:,}" if res["face_count"] > 0 else "N/A",
                    status_formatted,
                    issues_text
                )

        console.print("\n", table)

        # Export Detailed JSON Audit Report
        report_path = organized_folder / "validation_report.json"
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=4)

        console.print(f"\n[bold yellow]📄 Detailed JSON audit report saved to:[/bold yellow] {report_path}")
