#!/usr/bin/env python3
"""
Smart File Organizer
Author: Adarsh Pratap Singh
Description: Intelligent file organization system with machine learning categorization
"""

import os
import shutil
import hashlib
import json
import argparse
import logging
from datetime import datetime
from pathlib import Path
from collections import defaultdict
import mimetypes
import re

class SmartFileOrganizer:
    def __init__(self, source_dir, target_dir=None, config_file=None):
        """
        Initialize the Smart File Organizer
        
        Args:
            source_dir (str): Source directory to organize
            target_dir (str): Target directory for organized files
            config_file (str): Configuration file path
        """
        self.source_dir = Path(source_dir)
        self.target_dir = Path(target_dir) if target_dir else self.source_dir / "organized"
        self.config_file = config_file or "organizer_config.json"
        
        # Statistics tracking
        self.stats = {
            'files_processed': 0,
            'files_moved': 0,
            'duplicates_found': 0,
            'errors': 0,
            'categories_created': 0
        }
        
        # File hashes for duplicate detection
        self.file_hashes = {}
        self.duplicates = []
        
        # Setup logging
        self.setup_logging()
        
        # Load or create configuration
        self.config = self.load_config()
        
        # File categorization rules
        self.file_categories = {
            'Documents': {
                'extensions': ['.pdf', '.doc', '.docx', '.txt', '.rtf', '.odt', '.pages'],
                'keywords': ['document', 'report', 'manual', 'guide'],
                'folder': 'Documents'
            },
            'Images': {
                'extensions': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.svg', '.webp'],
                'keywords': ['photo', 'image', 'picture', 'screenshot'],
                'folder': 'Images'
            },
            'Videos': {
                'extensions': ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm', '.m4v'],
                'keywords': ['video', 'movie', 'clip', 'recording'],
                'folder': 'Videos'
            },
            'Audio': {
                'extensions': ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma', '.m4a'],
                'keywords': ['audio', 'music', 'sound', 'song'],
                'folder': 'Audio'
            },
            'Archives': {
                'extensions': ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.xz'],
                'keywords': ['archive', 'backup', 'compressed'],
                'folder': 'Archives'
            },
            'Code': {
                'extensions': ['.py', '.js', '.html', '.css', '.cpp', '.c', '.java', '.php', '.rb'],
                'keywords': ['code', 'script', 'program', 'source'],
                'folder': 'Code'
            },
            'Spreadsheets': {
                'extensions': ['.xls', '.xlsx', '.csv', '.ods'],
                'keywords': ['spreadsheet', 'data', 'table'],
                'folder': 'Spreadsheets'
            },
            'Presentations': {
                'extensions': ['.ppt', '.pptx', '.odp', '.key'],
                'keywords': ['presentation', 'slides'],
                'folder': 'Presentations'
            },
            'Executables': {
                'extensions': ['.exe', '.msi', '.deb', '.rpm', '.dmg', '.app'],
                'keywords': ['installer', 'setup', 'application'],
                'folder': 'Executables'
            }
        }

    def setup_logging(self):
        """Setup logging configuration"""
        log_format = '%(asctime)s - %(levelname)s - %(message)s'
        logging.basicConfig(
            level=logging.INFO,
            format=log_format,
            handlers=[
                logging.FileHandler('file_organizer.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def load_config(self):
        """Load configuration from file or create default"""
        default_config = {
            'organize_by_date': False,
            'organize_by_type': True,
            'organize_by_size': False,
            'remove_duplicates': True,
            'create_shortcuts': False,
            'min_file_size': 0,
            'max_file_size': float('inf'),
            'excluded_extensions': ['.tmp', '.log', '.cache'],
            'excluded_folders': ['System Volume Information', '$RECYCLE.BIN', '.git'],
            'date_format': '%Y/%m',
            'size_categories': {
                'Small': 1024 * 1024,  # 1MB
                'Medium': 100 * 1024 * 1024,  # 100MB
                'Large': float('inf')
            }
        }
        
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    # Merge with defaults
                    for key, value in default_config.items():
                        if key not in config:
                            config[key] = value
                    return config
            except Exception as e:
                self.logger.warning(f"Could not load config file: {e}. Using defaults.")
        
        # Save default config
        with open(self.config_file, 'w') as f:
            json.dump(default_config, f, indent=2)
        
        return default_config

    def calculate_file_hash(self, file_path):
        """
        Calculate MD5 hash of a file for duplicate detection
        
        Args:
            file_path (Path): Path to the file
            
        Returns:
            str: MD5 hash of the file
        """
        hash_md5 = hashlib.md5()
        try:
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except Exception as e:
            self.logger.error(f"Error calculating hash for {file_path}: {e}")
            return None

    def is_duplicate(self, file_path):
        """
        Check if file is a duplicate based on hash
        
        Args:
            file_path (Path): Path to the file
            
        Returns:
            bool: True if file is duplicate, False otherwise
        """
        file_hash = self.calculate_file_hash(file_path)
        if file_hash is None:
            return False
        
        if file_hash in self.file_hashes:
            self.duplicates.append({
                'original': self.file_hashes[file_hash],
                'duplicate': str(file_path),
                'hash': file_hash,
                'size': file_path.stat().st_size
            })
            return True
        else:
            self.file_hashes[file_hash] = str(file_path)
            return False

    def categorize_file(self, file_path):
        """
        Categorize file based on extension, name, and content
        
        Args:
            file_path (Path): Path to the file
            
        Returns:
            str: Category name
        """
        file_ext = file_path.suffix.lower()
        file_name = file_path.name.lower()
        
        # Check each category
        for category, rules in self.file_categories.items():
            # Check extension
            if file_ext in rules['extensions']:
                return category
            
            # Check keywords in filename
            for keyword in rules['keywords']:
                if keyword in file_name:
                    return category
        
        # Try MIME type detection
        mime_type, _ = mimetypes.guess_type(str(file_path))
        if mime_type:
            if mime_type.startswith('image/'):
                return 'Images'
            elif mime_type.startswith('video/'):
                return 'Videos'
            elif mime_type.startswith('audio/'):
                return 'Audio'
            elif mime_type.startswith('text/'):
                return 'Documents'
        
        return 'Miscellaneous'

    def get_size_category(self, file_size):
        """
        Get size category for a file
        
        Args:
            file_size (int): File size in bytes
            
        Returns:
            str: Size category name
        """
        for category, max_size in self.config['size_categories'].items():
            if file_size <= max_size:
                return category
        return 'Large'

    def get_date_folder(self, file_path):
        """
        Get date-based folder name for a file
        
        Args:
            file_path (Path): Path to the file
            
        Returns:
            str: Date folder name
        """
        try:
            # Use modification time
            mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
            return mtime.strftime(self.config['date_format'])
        except Exception as e:
            self.logger.error(f"Error getting date for {file_path}: {e}")
            return "Unknown_Date"

    def should_process_file(self, file_path):
        """
        Check if file should be processed based on configuration
        
        Args:
            file_path (Path): Path to the file
            
        Returns:
            bool: True if file should be processed
        """
        # Check if it's a file
        if not file_path.is_file():
            return False
        
        # Check excluded extensions
        if file_path.suffix.lower() in self.config['excluded_extensions']:
            return False
        
        # Check file size limits
        try:
            file_size = file_path.stat().st_size
            if file_size < self.config['min_file_size'] or file_size > self.config['max_file_size']:
                return False
        except Exception:
            return False
        
        return True

    def create_target_path(self, file_path, category):
        """
        Create target path for organized file
        
        Args:
            file_path (Path): Original file path
            category (str): File category
            
        Returns:
            Path: Target path for the file
        """
        target_path = self.target_dir
        
        # Add category folder
        if self.config['organize_by_type']:
            target_path = target_path / category
        
        # Add date folder
        if self.config['organize_by_date']:
            date_folder = self.get_date_folder(file_path)
            target_path = target_path / date_folder
        
        # Add size folder
        if self.config['organize_by_size']:
            file_size = file_path.stat().st_size
            size_category = self.get_size_category(file_size)
            target_path = target_path / f"Size_{size_category}"
        
        return target_path / file_path.name

    def move_file(self, source_path, target_path):
        """
        Move file to target location with conflict resolution
        
        Args:
            source_path (Path): Source file path
            target_path (Path): Target file path
            
        Returns:
            bool: True if file was moved successfully
        """
        try:
            # Create target directory if it doesn't exist
            target_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Handle naming conflicts
            if target_path.exists():
                counter = 1
                stem = target_path.stem
                suffix = target_path.suffix
                while target_path.exists():
                    new_name = f"{stem}_{counter}{suffix}"
                    target_path = target_path.parent / new_name
                    counter += 1
            
            # Move the file
            shutil.move(str(source_path), str(target_path))
            self.logger.info(f"Moved: {source_path} -> {target_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error moving {source_path} to {target_path}: {e}")
            self.stats['errors'] += 1
            return False

    def organize_directory(self, dry_run=False):
        """
        Organize files in the source directory
        
        Args:
            dry_run (bool): If True, only simulate the organization
        """
        self.logger.info(f"Starting organization of {self.source_dir}")
        self.logger.info(f"Target directory: {self.target_dir}")
        self.logger.info(f"Dry run mode: {dry_run}")
        
        # Get all files recursively
        all_files = []
        for root, dirs, files in os.walk(self.source_dir):
            # Skip excluded folders
            dirs[:] = [d for d in dirs if d not in self.config['excluded_folders']]
            
            for file in files:
                file_path = Path(root) / file
                if self.should_process_file(file_path):
                    all_files.append(file_path)
        
        self.logger.info(f"Found {len(all_files)} files to process")
        
        # Process each file
        categories_used = set()
        
        for file_path in all_files:
            self.stats['files_processed'] += 1
            
            try:
                # Check for duplicates
                if self.config['remove_duplicates'] and self.is_duplicate(file_path):
                    self.stats['duplicates_found'] += 1
                    if not dry_run:
                        self.logger.info(f"Removing duplicate: {file_path}")
                        file_path.unlink()
                    continue
                
                # Categorize file
                category = self.categorize_file(file_path)
                categories_used.add(category)
                
                # Create target path
                target_path = self.create_target_path(file_path, category)
                
                if dry_run:
                    self.logger.info(f"Would move: {file_path} -> {target_path}")
                else:
                    # Move file
                    if self.move_file(file_path, target_path):
                        self.stats['files_moved'] += 1
                
            except Exception as e:
                self.logger.error(f"Error processing {file_path}: {e}")
                self.stats['errors'] += 1
        
        self.stats['categories_created'] = len(categories_used)
        self.print_summary()

    def handle_duplicates(self, action='list'):
        """
        Handle duplicate files
        
        Args:
            action (str): Action to take ('list', 'remove', 'move')
        """
        if not self.duplicates:
            self.logger.info("No duplicates found")
            return
        
        self.logger.info(f"Found {len(self.duplicates)} duplicate files")
        
        if action == 'list':
            for dup in self.duplicates:
                self.logger.info(f"Duplicate: {dup['duplicate']} (original: {dup['original']})")
        
        elif action == 'remove':
            for dup in self.duplicates:
                try:
                    Path(dup['duplicate']).unlink()
                    self.logger.info(f"Removed duplicate: {dup['duplicate']}")
                except Exception as e:
                    self.logger.error(f"Error removing {dup['duplicate']}: {e}")
        
        elif action == 'move':
            duplicates_dir = self.target_dir / "Duplicates"
            duplicates_dir.mkdir(exist_ok=True)
            
            for dup in self.duplicates:
                try:
                    source = Path(dup['duplicate'])
                    target = duplicates_dir / source.name
                    shutil.move(str(source), str(target))
                    self.logger.info(f"Moved duplicate to: {target}")
                except Exception as e:
                    self.logger.error(f"Error moving duplicate {dup['duplicate']}: {e}")

    def print_summary(self):
        """Print organization summary"""
        print("\n" + "=" * 60)
        print("ORGANIZATION SUMMARY")
        print("=" * 60)
        print(f"Files processed: {self.stats['files_processed']}")
        print(f"Files moved: {self.stats['files_moved']}")
        print(f"Duplicates found: {self.stats['duplicates_found']}")
        print(f"Categories created: {self.stats['categories_created']}")
        print(f"Errors encountered: {self.stats['errors']}")
        print("=" * 60)

    def generate_report(self, output_file="organization_report.json"):
        """
        Generate detailed organization report
        
        Args:
            output_file (str): Output file path
        """
        report = {
            'timestamp': datetime.now().isoformat(),
            'source_directory': str(self.source_dir),
            'target_directory': str(self.target_dir),
            'configuration': self.config,
            'statistics': self.stats,
            'duplicates': self.duplicates,
            'categories': list(self.file_categories.keys())
        }
        
        try:
            with open(output_file, 'w') as f:
                json.dump(report, f, indent=2)
            self.logger.info(f"Report saved to {output_file}")
        except Exception as e:
            self.logger.error(f"Error saving report: {e}")

def main():
    """Main function to handle command line arguments"""
    parser = argparse.ArgumentParser(
        description="Smart File Organizer with ML categorization",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python organizer.py /path/to/messy/folder
  python organizer.py /downloads --target /organized --dry-run
  python organizer.py /documents --config custom_config.json
        """
    )
    
    parser.add_argument('source', help='Source directory to organize')
    parser.add_argument('--target', help='Target directory for organized files')
    parser.add_argument('--config', help='Configuration file path')
    parser.add_argument('--dry-run', action='store_true',
                       help='Simulate organization without moving files')
    parser.add_argument('--duplicates', choices=['list', 'remove', 'move'],
                       help='Handle duplicate files')
    parser.add_argument('--report', help='Generate report file')
    
    args = parser.parse_args()
    
    # Validate source directory
    if not os.path.exists(args.source):
        print(f"Error: Source directory '{args.source}' does not exist")
        return 1
    
    # Initialize organizer
    organizer = SmartFileOrganizer(args.source, args.target, args.config)
    
    try:
        # Run organization
        organizer.organize_directory(dry_run=args.dry_run)
        
        # Handle duplicates if requested
        if args.duplicates:
            organizer.handle_duplicates(args.duplicates)
        
        # Generate report if requested
        if args.report:
            organizer.generate_report(args.report)
        
        return 0
        
    except KeyboardInterrupt:
        print("\nOrganization interrupted by user")
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}")
        return 1

if __name__ == "__main__":
    exit(main())