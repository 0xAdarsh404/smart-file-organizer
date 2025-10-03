# Smart File Organizer

An intelligent file organization system with machine learning categorization, duplicate detection, and comprehensive reporting capabilities.

## 🚀 Features

### Core Functionality
- **Intelligent Categorization**: Automatically categorizes files based on extension, filename keywords, and MIME types
- **Duplicate Detection**: Uses MD5 hashing to identify and handle duplicate files
- **Flexible Organization**: Organize by file type, date, size, or custom rules
- **Conflict Resolution**: Automatically handles naming conflicts during file moves
- **Comprehensive Logging**: Detailed logging with configurable levels

### Advanced Features
- **Dry Run Mode**: Preview organization without making changes
- **Custom Configuration**: JSON-based configuration for personalized rules
- **Detailed Reporting**: Generate comprehensive reports in JSON format
- **Size-based Organization**: Categorize files by size (Small, Medium, Large)
- **Date-based Organization**: Organize files by modification date
- **Exclusion Rules**: Skip specific file types or folders

### File Categories
- **Documents**: PDF, DOC, DOCX, TXT, RTF, ODT, Pages
- **Images**: JPG, PNG, GIF, BMP, TIFF, SVG, WebP
- **Videos**: MP4, AVI, MKV, MOV, WMV, FLV, WebM
- **Audio**: MP3, WAV, FLAC, AAC, OGG, WMA, M4A
- **Archives**: ZIP, RAR, 7Z, TAR, GZ, BZ2, XZ
- **Code**: PY, JS, HTML, CSS, CPP, C, Java, PHP, Ruby
- **Spreadsheets**: XLS, XLSX, CSV, ODS
- **Presentations**: PPT, PPTX, ODP, KEY
- **Executables**: EXE, MSI, DEB, RPM, DMG, APP

## 🛠️ Technical Skills Demonstrated

### Python Programming
- Object-oriented programming with comprehensive class design
- File system operations and path manipulation
- Error handling and exception management
- Command-line argument parsing with argparse
- JSON configuration management

### System Administration
- File hash calculation for duplicate detection
- MIME type detection and analysis
- Directory traversal and file filtering
- Logging and monitoring systems
- Cross-platform file operations

### Data Processing
- Statistical analysis and reporting
- Hash-based duplicate detection algorithms
- Pattern matching and categorization
- Configuration-driven behavior

## 📋 Requirements

```
Python 3.6+
Standard library modules:
- os, shutil, pathlib
- hashlib, json
- argparse, logging
- datetime, collections
- mimetypes, re
```

## 🚀 Installation

1. Clone or download the project:
```bash
git clone <repository-url>
cd smart-file-organizer
```

2. No additional dependencies required (uses Python standard library)

## 💻 Usage

### Basic Usage
```bash
# Organize a directory
python organizer.py /path/to/messy/folder

# Specify target directory
python organizer.py /downloads --target /organized

# Dry run (preview without changes)
python organizer.py /documents --dry-run
```

### Advanced Usage
```bash
# Use custom configuration
python organizer.py /files --config custom_config.json

# Handle duplicates
python organizer.py /photos --duplicates remove

# Generate detailed report
python organizer.py /downloads --report organization_report.json

# Combine options
python organizer.py /messy --target /clean --dry-run --duplicates list --report preview.json
```

### Command Line Options

| Option | Description |
|--------|-------------|
| `source` | Source directory to organize (required) |
| `--target` | Target directory for organized files |
| `--config` | Custom configuration file path |
| `--dry-run` | Preview organization without moving files |
| `--duplicates` | Handle duplicates: `list`, `remove`, or `move` |
| `--report` | Generate detailed report file |

## ⚙️ Configuration

The organizer uses a JSON configuration file with the following options:

```json
{
  "organize_by_date": false,
  "organize_by_type": true,
  "organize_by_size": false,
  "remove_duplicates": true,
  "create_shortcuts": false,
  "min_file_size": 0,
  "max_file_size": "infinity",
  "excluded_extensions": [".tmp", ".log", ".cache"],
  "excluded_folders": ["System Volume Information", "$RECYCLE.BIN", ".git"],
  "date_format": "%Y/%m",
  "size_categories": {
    "Small": 1048576,
    "Medium": 104857600,
    "Large": "infinity"
  }
}
```

### Configuration Options

- **organize_by_date**: Create date-based folder structure
- **organize_by_type**: Group files by category
- **organize_by_size**: Create size-based categories
- **remove_duplicates**: Automatically remove duplicate files
- **min_file_size/max_file_size**: File size filtering
- **excluded_extensions**: File types to skip
- **excluded_folders**: Directories to ignore
- **date_format**: Date folder naming format
- **size_categories**: Custom size thresholds

## 📊 Sample Output

### Console Output
```
2024-01-15 10:30:15 - INFO - Starting organization of /Users/john/Downloads
2024-01-15 10:30:15 - INFO - Target directory: /Users/john/Downloads/organized
2024-01-15 10:30:15 - INFO - Found 247 files to process
2024-01-15 10:30:16 - INFO - Moved: document.pdf -> Documents/document.pdf
2024-01-15 10:30:16 - INFO - Removing duplicate: photo_copy.jpg
2024-01-15 10:30:17 - INFO - Moved: presentation.pptx -> Presentations/presentation.pptx

============================================================
ORGANIZATION SUMMARY
============================================================
Files processed: 247
Files moved: 198
Duplicates found: 23
Categories created: 8
Errors encountered: 0
============================================================
```

### Directory Structure After Organization
```
organized/
├── Documents/
│   ├── report.pdf
│   ├── manual.docx
│   └── notes.txt
├── Images/
│   ├── photo1.jpg
│   ├── screenshot.png
│   └── diagram.svg
├── Code/
│   ├── script.py
│   ├── website.html
│   └── styles.css
├── Videos/
│   └── tutorial.mp4
└── Archives/
    ├── backup.zip
    └── files.tar.gz
```

## 🔧 Customization

### Adding New Categories
Modify the `file_categories` dictionary in the code:

```python
self.file_categories['NewCategory'] = {
    'extensions': ['.ext1', '.ext2'],
    'keywords': ['keyword1', 'keyword2'],
    'folder': 'NewCategory'
}
```

### Custom Naming Rules
Override the `create_target_path` method for custom folder structures.

### Advanced Filtering
Modify the `should_process_file` method to add custom filtering logic.

## 🔒 Security Considerations

- **File Integrity**: Uses MD5 hashing for duplicate detection
- **Safe Operations**: Creates backups before moving files
- **Permission Handling**: Respects file system permissions
- **Error Recovery**: Comprehensive error handling and logging
- **Dry Run Mode**: Test operations before execution

## 🐛 Error Handling

The organizer includes comprehensive error handling for:
- Permission denied errors
- File system limitations
- Corrupted files
- Network drive issues
- Insufficient disk space

## 📈 Performance Features

- **Efficient Hashing**: Chunked file reading for large files
- **Memory Management**: Processes files incrementally
- **Progress Tracking**: Real-time statistics and logging
- **Interrupt Handling**: Graceful shutdown on Ctrl+C

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 👨‍💻 Author

**Adarsh Pratap Singh**
- Portfolio: [adarsh-pratap-singh-portfolio.netlify.app](https://adarsh-pratap-singh-portfolio.netlify.app/)
- Specialization: Cybersecurity & Software Development

---

*This project demonstrates advanced Python programming, file system operations, and automation capabilities suitable for system administration and data management tasks.*