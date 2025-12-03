# Auto Duplicate File Cleaner

Automatically scans your Downloads folder, detects duplicate files using SHA-256 hashing, and safely removes or quarantines duplicate copies with full logs and Kiro-powered workflow.

## 🎯 What is This?

This project automatically finds and removes duplicate files from your Downloads folder. Your Downloads folder often contains:
- Same file downloaded twice
- Copies of images, PDFs, videos, ZIP files
- Files renamed automatically as "(1), (2), (3)" but contain identical content

Manually deleting these files takes time and is boring. **This script automates the entire process.**

## ✨ Features

- 🔍 **Recursive Scanning**: Scans entire Downloads folder including subdirectories
- 🔐 **SHA-256 Hashing**: Detects duplicates based on file content, not filename
- 🛡️ **Safe Modes**: Dry-run preview, quarantine mode (default), or permanent delete
- 📊 **Detailed Logging**: Generates comprehensive log files with all actions
- 💾 **Space Tracking**: Shows total disk space saved
- 🤖 **Kiro Integration**: Automated workflow support via Kiro

## 📋 Requirements

- Python 3.6 or higher
- No external dependencies (uses only Python standard library)

## 🚀 Quick Start

### Basic Usage (Quarantine Mode - Safe)

```bash
python auto-duplicate-cleaner.py --path Downloads
```

This will:
1. Scan your Downloads folder
2. Find duplicate files
3. Move duplicates to `Downloads/Duplicates_Quarantine/`
4. Generate a log file

### Preview Mode (Dry Run)

See what would be deleted without making any changes:

```bash
python auto-duplicate-cleaner.py --path Downloads --dry-run
```

### Permanent Delete Mode (Use with Caution!)

⚠️ **Warning**: This permanently deletes duplicate files. Use only if you're certain:

```bash
python auto-duplicate-cleaner.py --path Downloads --delete
```

## 📖 Detailed Workflow

### Step 1: Scanning the Downloads Folder

The script recursively reads every file inside your Downloads folder:
- `C:/Users/YourName/Downloads` (Windows)
- `/home/yourname/Downloads` (Linux/Mac)

It goes through all files and sub-folders using recursive scanning.

### Step 2: Generating File Hashes (SHA-256)

To check if two files are identical, the script does **not** use filenames. Instead, it uses **SHA-256 hashing**, which analyzes file content.

**If two files produce the same SHA-256 hash → they are duplicates.**

**Example:**
```
file1.pdf → hash: abcd5432...
file1(1).pdf → hash: abcd5432...
→ SAME HASH = SAME FILE = DUPLICATE
```

### Step 3: Grouping Duplicates

All files with the same hash are grouped together. The script then decides which one to keep:
- **Keeps**: The oldest file (by modification time)
- **Marks as duplicate**: All other copies

**Example:**
```
Group 1 (Hash: xyz123):
- image.png (KEPT - oldest)
- image (1).png (DUPLICATE)
- image copy.png (DUPLICATE)
```

### Step 4: Deleting or Quarantining Duplicates

There are three modes:

#### 1️⃣ Dry Run (Preview Mode)
```bash
python auto-duplicate-cleaner.py --path Downloads --dry-run
```
Shows what will be deleted but does not touch files.

#### 2️⃣ Quarantine Mode (SAFE Mode – Default)
```bash
python auto-duplicate-cleaner.py --path Downloads
```
Moves duplicates to a folder: `Downloads/Duplicates_Quarantine/`

#### 3️⃣ Permanent Delete (Dangerous – Only if you choose)
```bash
python auto-duplicate-cleaner.py --path Downloads --delete
```
Deletes duplicate files from your system completely.

### Step 5: Logging Results

After the scan, the script generates a log file:
```
duplicate_cleaner_log_1733401293.txt
```

It contains:
- ✅ All scanned files
- ✅ Duplicate groups
- ✅ Files deleted or quarantined
- ✅ Total space saved

This log is useful for the Kiro challenge as proof of execution.

## 🤖 Kiro Integration

This project includes a Kiro workflow file (`.kiro/workflow.yaml`) that allows you to run the duplicate cleaner automatically.

### Using Kiro

1. Ensure Kiro is installed and configured
2. The workflow accepts two inputs:
   - `target_path`: Directory to scan (default: "Downloads")
   - `mode`: Execution mode - "dry-run", "quarantine", or "delete" (default: "quarantine")

3. Run via Kiro CLI or UI

The workflow will:
- Check Python installation
- Run the duplicate cleaner in the specified mode
- Display generated log files

## 📁 Project Structure

```
Auto-Duplicate-Cleaner/
│
├── auto-duplicate-cleaner.py       ← Main Python script
├── README.md                       ← This file
├── docs/                           ← Screenshots for blog (optional)
│
└── .kiro/
    └── workflow.yaml               ← Kiro automation workflow file
```

## 📝 Command Line Options

```
usage: auto-duplicate-cleaner.py [-h] [--path PATH] [--dry-run] [--delete]

options:
  -h, --help          Show help message
  --path PATH         Path to directory to scan (default: Downloads)
  --dry-run           Preview mode: show what would be deleted
  --delete            Permanent delete mode (use with caution!)
```

## 🔒 Safety Features

- **Quarantine Mode (Default)**: Duplicates are moved, not deleted
- **Dry Run Mode**: Preview changes before applying
- **Comprehensive Logging**: Every action is logged
- **Oldest File Preserved**: Keeps the original file, removes copies

## 📊 Example Output

```
============================================================
AUTO DUPLICATE FILE CLEANER
============================================================

Scanning directory: C:\Users\YourName\Downloads
This may take a while for large directories...

Scanning complete! Found 1,234 files.

Analyzing file hashes for duplicates...

Found 15 duplicate groups.

============================================================
QUARANTINE MODE - Duplicates will be moved to quarantine
============================================================

Duplicate Group (Hash: abcd5432efgh...)
  Keeping: Downloads\image.png
  Duplicates (2):
    - Downloads\image (1).png (2.45 MB)
      → QUARANTINED
    - Downloads\image copy.png (2.45 MB)
      → QUARANTINED

============================================================
Total space saved: 125.67 MB
============================================================

Log file generated: duplicate_cleaner_log_1733401293.txt
```

## 🐛 Troubleshooting

### Permission Errors
If you get permission errors, ensure:
- You have read/write access to the target directory
- Files are not locked by other applications

### Large Directories
For very large directories (10,000+ files), scanning may take several minutes. The script shows progress every 100 files.

### Quarantine Folder
If the quarantine folder already exists, files will be moved there. You can manually review and delete files from `Duplicates_Quarantine/` later.

## 📄 License

This project is open source and available for personal use.

## 🤝 Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

## 📧 Support

For issues or questions, please open an issue on the GitHub repository.

---

**Built with ❤️ for automating boring tasks**

