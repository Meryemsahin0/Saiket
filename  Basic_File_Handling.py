import os
import re
from datetime import datetime

class CyberTextProcessor:
    """An advanced text processing system with safety backups, regex support, and rigorous error handling."""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.backup_path = f"{file_path}.{datetime.now().strftime('%Y%m%d_%H%M%S')}.bak"
        self.content = ""
        
    def log_status(self, status_type: str, message: str):
        """Standardized logger for system events."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] [{status_type.upper()}] {message}")

    def load_file(self) -> bool:
        """Reads file content with strict exception safety blocks."""
        self.log_status("info", f"Attempting to establish connection with: {self.file_path}")
        
        if not os.path.exists(self.file_path):
            self.log_status("error", f"File Matrix Violation: '{self.file_path}' does not exist.")
            return False
            
        try:
            # Using UTF-8 as standard, fallback to error handling if binary/corrupt
            with open(self.file_path, 'r', encoding='utf-8') as file:
                self.content = file.read()
            self.log_status("success", f"File loaded successfully. Size: {len(self.content)} characters.")
            return True
            
        except PermissionError:
            self.log_status("error", "Access Denied! You do not have administrative permissions to read this file.")
        except UnicodeDecodeError:
            self.log_status("error", "Codec Error: File contains incompatible characters or invalid encoding (Not UTF-8).")
        except Exception as e:
            self.log_status("error", f"An unexpected read failure occurred: {str(e)}")
        return False

    def create_safety_backup(self) -> bool:
        """Generates a secure snapshot of the file prior to write operations."""
        try:
            with open(self.backup_path, 'w', encoding='utf-8') as backup:
                backup.write(self.content)
            self.log_status("backup", f"Safety snapshot created at: {self.backup_path}")
            return True
        except Exception as e:
            self.log_status("critical", f"Failed to generate safety backup. Aborting write! Error: {str(e)}")
            return False

    def execute_replace(self, target: str, replacement: str, use_regex: bool = False) -> int:
        """Executes text transformation and tracks metrics."""
        if not self.content:
            self.log_status("warning", "Mainframe data cache is empty. No operations performed.")
            return 0

        initial_len = len(self.content)
        
        try:
            if use_regex:
                self.log_status("process", f"Compiling RegEx pattern: r'{target}'")
                pattern = re.compile(target)
                matches = len(pattern.findall(self.content))
                self.content = pattern.sub(replacement, self.content)
                changes = matches
            else:
                self.log_status("process", f"Searching for exact string: '{target}'")
                changes = self.content.count(target)
                self.content = self.content.replace(target, replacement)
                
            final_len = len(self.content)
            self.log_status("analytics", f"Transformation complete. Modifications: {changes} instances.")
            self.log_status("analytics", f"Delta shift: {final_len - initial_len} chars.")
            return changes
            
        except re.error as regex_err:
            self.log_status("error", f"Malformed Regular Expression syntax: {str(regex_err)}")
            return 0

    def commit_changes(self) -> bool:
        """Saves processed text back to the original file source securely."""
        # Step 1: Enforce safety backup first
        if not self.create_safety_backup():
            return False
            
        self.log_status("info", "Committing payload changes to storage...")
        try:
            with open(self.file_path, 'w', encoding='utf-8') as file:
                file.write(self.content)
            self.log_status("success", "Main storage synchronized. File rewritten perfectly!")
            return True
            
        except IOError as io_err:
            self.log_status("critical", f"I/O Device failure during save (Disk full/disconnected): {str(io_err)}")
        except Exception as e:
            self.log_status("critical", f"Critical save failure: {str(e)}")
        return False


# ==========================================
# INTERACTIVE TERMINAL INTERFACE (CLI)
# ==========================================
def main():
    print("=" * 60)
    print(" 🛠️  ENTERPRISE FILE MATRIX PROCESSOR v3.0  🛠️ ".center(60, "■"))
    print("=" * 60)
    
    file_target = input("👉 Enter the absolute or relative path to your text file: ").strip()
    processor = CyberTextProcessor(file_target)
    
    # Try loading the file
    if not processor.load_file():
        print("\n❌ Initialization failed. Closing pipeline.")
        return

    print("\n" + "-"*40)
    print("⚙️ OPERATION CONFIGURATION")
    print("-"*40)
    target_word = input("🔍 Enter string/pattern to FIND   : ")
    replace_word = input("✏️  Enter string to REPLACE with : ")
    
    mode_choice = input("🧠 Use Advanced Regex Pattern Matching? (y/N): ").strip().lower()
    is_regex = mode_choice == 'y'

    print("\n" + "-"*40)
    print("🚀 EXECUTING PIPELINE")
    print("-"*40)
    
    # Perform the processing operation
    modifications = processor.execute_replace(target_word, replace_word, use_regex=is_regex)
    
    if modifications > 0:
        save_choice = input("\n💾 Changes calculated. Commit changes to file system? (y/N): ").strip().lower()
        if save_choice == 'y':
            processor.commit_changes()
        else:
            processor.log_status("abort", "Session closed without saving changes.")
    else:
        processor.log_status("info", "No records matched the criteria. Storage left un-modified.")

    print("\n" + "=" * 60)
    print(" 🏁 PROCESSING PIPELINE CLOSED ".center(60, "■"))
    print("=" * 60)

if __name__ == "__main__":
    main()