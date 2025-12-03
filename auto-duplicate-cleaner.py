#!/usr/bin/env python3
"""
Auto Duplicate File Cleaner
Automatically scans Downloads folder, detects duplicate files using SHA-256 hashing,
and safely removes or quarantines duplicate copies with full logs.
"""

import os
import sys
import hashlib
import shutil
import argparse
import time
from pathlib import Path
from collections import defaultdict
from datetime import datetime

# Fix Windows console encoding issues
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except (AttributeError, ValueError):
        # Python < 3.7 or encoding not available
        pass


class DuplicateCleaner:
    def __init__(self, target_path, dry_run=False, delete_mode=False):
        # Resolve path - if "Downloads" is specified, use actual user Downloads folder
        if target_path == "Downloads" or target_path.lower() == "downloads":
            # Get user's Downloads folder
            if os.name == 'nt':  # Windows
                downloads_path = Path.home() / "Downloads"
            else:  # Linux/Mac
                downloads_path = Path.home() / "Downloads"
            self.target_path = downloads_path.resolve()
        else:
            self.target_path = Path(target_path).expanduser().resolve()
        
        self.dry_run = dry_run
        self.delete_mode = delete_mode
        self.quarantine_path = self.target_path / "Duplicates_Quarantine"
        self.file_hashes = defaultdict(list)
        self.scanned_files = []
        self.duplicates_found = []
        self.actions_taken = []
        self.total_space_saved = 0
        
    def calculate_sha256(self, file_path):
        """Calculate SHA-256 hash of a file."""
        sha256_hash = hashlib.sha256()
        try:
            with open(file_path, "rb") as f:
                # Read file in chunks to handle large files efficiently
                for byte_block in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(byte_block)
            return sha256_hash.hexdigest()
        except (IOError, OSError) as e:
            print(f"Error reading {file_path}: {e}")
            return None
    
    def scan_directory(self):
        """Recursively scan directory and calculate hashes for all files."""
        print(f"Scanning directory: {self.target_path}")
        print("This may take a while for large directories...\n")
        
        file_count = 0
        for root, dirs, files in os.walk(self.target_path):
            # Skip the quarantine folder itself
            if "Duplicates_Quarantine" in root:
                continue
                
            for file in files:
                file_path = Path(root) / file
                file_count += 1
                
                if file_count % 100 == 0:
                    print(f"Scanned {file_count} files...", end='\r')
                
                file_hash = self.calculate_sha256(file_path)
                if file_hash:
                    file_size = file_path.stat().st_size
                    file_mtime = file_path.stat().st_mtime
                    self.file_hashes[file_hash].append({
                        'path': file_path,
                        'size': file_size,
                        'mtime': file_mtime
                    })
                    self.scanned_files.append({
                        'path': str(file_path),
                        'hash': file_hash,
                        'size': file_size
                    })
        
        print(f"\nScanning complete! Found {file_count} files.\n")
    
    def find_duplicates(self):
        """Group files by hash and identify duplicates."""
        print("Analyzing file hashes for duplicates...\n")
        
        for file_hash, files in self.file_hashes.items():
            if len(files) > 1:
                # Sort by modification time (oldest first)
                files.sort(key=lambda x: x['mtime'])
                
                # Keep the oldest file, mark others as duplicates
                original = files[0]
                duplicates = files[1:]
                
                self.duplicates_found.append({
                    'hash': file_hash,
                    'original': original,
                    'duplicates': duplicates
                })
        
        print(f"Found {len(self.duplicates_found)} duplicate groups.\n")
    
    def process_duplicates(self):
        """Process duplicates based on mode (dry-run, quarantine, or delete)."""
        if not self.duplicates_found:
            print("No duplicates found! Your Downloads folder is clean.\n")
            return
        
        if self.dry_run:
            print("=" * 60)
            print("DRY RUN MODE - No files will be modified")
            print("=" * 60)
        elif self.delete_mode:
            print("=" * 60)
            print("DELETE MODE - Duplicates will be permanently deleted!")
            print("=" * 60)
        else:
            print("=" * 60)
            print("QUARANTINE MODE - Duplicates will be moved to quarantine")
            print("=" * 60)
        
        print()
        
        for group in self.duplicates_found:
            original = group['original']
            duplicates = group['duplicates']
            
            print(f"Duplicate Group (Hash: {group['hash'][:16]}...)")
            print(f"  Keeping: {self._safe_print_path(original['path'])}")
            print(f"  Duplicates ({len(duplicates)}):")
            
            for dup in duplicates:
                dup_path = dup['path']
                dup_size = dup['size']
                print(f"    - {self._safe_print_path(dup_path)} ({self._format_size(dup_size)})")
                
                if self.dry_run:
                    action = "Would be removed"
                    self.actions_taken.append({
                        'action': 'dry-run',
                        'file': str(dup_path),
                        'size': dup_size
                    })
                elif self.delete_mode:
                    try:
                        dup_path.unlink()
                        action = "DELETED"
                        self.actions_taken.append({
                            'action': 'deleted',
                            'file': str(dup_path),
                            'size': dup_size
                        })
                        self.total_space_saved += dup_size
                    except Exception as e:
                        action = f"ERROR: {e}"
                        self.actions_taken.append({
                            'action': 'error',
                            'file': str(dup_path),
                            'error': str(e)
                        })
                else:  # Quarantine mode
                    try:
                        # Create quarantine folder if it doesn't exist
                        self.quarantine_path.mkdir(exist_ok=True)
                        
                        # Create relative path structure in quarantine
                        rel_path = dup_path.relative_to(self.target_path)
                        quarantine_file = self.quarantine_path / rel_path
                        quarantine_file.parent.mkdir(parents=True, exist_ok=True)
                        
                        # Move file to quarantine
                        shutil.move(str(dup_path), str(quarantine_file))
                        action = "QUARANTINED"
                        self.actions_taken.append({
                            'action': 'quarantined',
                            'file': str(dup_path),
                            'quarantine': str(quarantine_file),
                            'size': dup_size
                        })
                        self.total_space_saved += dup_size
                    except Exception as e:
                        action = f"ERROR: {e}"
                        self.actions_taken.append({
                            'action': 'error',
                            'file': str(dup_path),
                            'error': str(e)
                        })
                
                print(f"      -> {action}")
            
            print()
        
        print("=" * 60)
        print(f"Total space saved: {self._format_size(self.total_space_saved)}")
        print("=" * 60)
    
    def _format_size(self, size_bytes):
        """Format file size in human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} PB"
    
    def _safe_print_path(self, path):
        """Safely format a file path, handling Unicode encoding errors."""
        path_str = str(path)
        try:
            # Test if we can encode it
            path_str.encode(sys.stdout.encoding or 'utf-8')
            return path_str
        except (UnicodeEncodeError, AttributeError):
            # Fallback to ASCII with replacement characters
            return path_str.encode('ascii', 'replace').decode('ascii')
    
    def generate_log(self):
        """Generate a detailed log file."""
        timestamp = int(time.time())
        log_filename = f"duplicate_cleaner_log_{timestamp}.txt"
        log_path = Path(log_filename)
        
        with open(log_path, 'w', encoding='utf-8') as log_file:
            log_file.write("=" * 80 + "\n")
            log_file.write("AUTO DUPLICATE FILE CLEANER - EXECUTION LOG\n")
            log_file.write("=" * 80 + "\n\n")
            
            log_file.write(f"Execution Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            log_file.write(f"Target Directory: {self.target_path}\n")
            log_file.write(f"Mode: {'DRY RUN' if self.dry_run else 'DELETE' if self.delete_mode else 'QUARANTINE'}\n")
            log_file.write(f"Total Files Scanned: {len(self.scanned_files)}\n")
            log_file.write(f"Duplicate Groups Found: {len(self.duplicates_found)}\n")
            log_file.write(f"Total Space Saved: {self._format_size(self.total_space_saved)}\n\n")
            
            log_file.write("=" * 80 + "\n")
            log_file.write("SCANNED FILES\n")
            log_file.write("=" * 80 + "\n\n")
            for file_info in self.scanned_files:
                log_file.write(f"File: {file_info['path']}\n")
                log_file.write(f"  Hash: {file_info['hash']}\n")
                log_file.write(f"  Size: {self._format_size(file_info['size'])}\n\n")
            
            log_file.write("=" * 80 + "\n")
            log_file.write("DUPLICATE GROUPS\n")
            log_file.write("=" * 80 + "\n\n")
            for group in self.duplicates_found:
                log_file.write(f"Hash: {group['hash']}\n")
                log_file.write(f"  Original (Kept): {group['original']['path']}\n")
                log_file.write(f"  Duplicates:\n")
                for dup in group['duplicates']:
                    log_file.write(f"    - {dup['path']} ({self._format_size(dup['size'])})\n")
                log_file.write("\n")
            
            log_file.write("=" * 80 + "\n")
            log_file.write("ACTIONS TAKEN\n")
            log_file.write("=" * 80 + "\n\n")
            for action in self.actions_taken:
                log_file.write(f"Action: {action['action'].upper()}\n")
                log_file.write(f"  File: {action['file']}\n")
                if 'quarantine' in action:
                    log_file.write(f"  Quarantine: {action['quarantine']}\n")
                if 'error' in action:
                    log_file.write(f"  Error: {action['error']}\n")
                if 'size' in action:
                    log_file.write(f"  Size: {self._format_size(action['size'])}\n")
                log_file.write("\n")
        
        print(f"\nLog file generated: {log_path}")
        return log_path
    
    def run(self):
        """Execute the complete duplicate cleaning workflow."""
        if not self.target_path.exists():
            print(f"Error: Directory '{self.target_path}' does not exist!")
            return
        
        if not self.target_path.is_dir():
            print(f"Error: '{self.target_path}' is not a directory!")
            return
        
        print("\n" + "=" * 60)
        print("AUTO DUPLICATE FILE CLEANER")
        print("=" * 60)
        print()
        
        # Step 1: Scan directory
        self.scan_directory()
        
        # Step 2: Find duplicates
        self.find_duplicates()
        
        # Step 3: Process duplicates
        self.process_duplicates()
        
        # Step 4: Generate log
        log_path = self.generate_log()
        
        print("\n" + "=" * 60)
        print("PROCESS COMPLETE!")
        print("=" * 60)
        print(f"Check the log file for details: {log_path}\n")


def main():
    parser = argparse.ArgumentParser(
        description="Automatically scan Downloads folder and remove duplicate files using SHA-256 hashing",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Preview mode (dry-run)
  python auto-duplicate-cleaner.py --path Downloads --dry-run
  
  # Quarantine mode (default - safe)
  python auto-duplicate-cleaner.py --path Downloads
  
  # Permanent delete mode (dangerous)
  python auto-duplicate-cleaner.py --path Downloads --delete
        """
    )
    
    parser.add_argument(
        '--path',
        type=str,
        default='Downloads',
        help='Path to directory to scan (default: Downloads)'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Preview mode: show what would be deleted without making changes'
    )
    
    parser.add_argument(
        '--delete',
        action='store_true',
        help='Permanent delete mode: permanently delete duplicate files (use with caution!)'
    )
    
    args = parser.parse_args()
    
    cleaner = DuplicateCleaner(
        target_path=args.path,
        dry_run=args.dry_run,
        delete_mode=args.delete
    )
    
    cleaner.run()


if __name__ == "__main__":
    main()

