import os
import re
from collections import Counter
from datetime import datetime
from prettytable import PrettyTable

class TextAnalyticsEngine:
    """Advanced structural text analysis engine for file parsing and word frequency mapping."""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.raw_content = ""
        self.metrics = {
            "total_lines": 0,
            "total_words": 0,
            "char_with_spaces": 0,
            "char_no_spaces": 0
        }
        self.word_frequencies = Counter()
        
        # Standard english stopwords list to clean up the frequency analysis
        self.stopwords = {
            'the', 'a', 'an', 'and', 'or', 'but', 'if', 'then', 'else', 'as', 'at', 
            'by', 'for', 'from', 'in', 'into', 'of', 'off', 'on', 'onto', 'out', 
            'over', 'to', 'up', 'with', 'is', 'was', 'were', 'am', 'are', 'be', 
            'been', 'being', 'have', 'has', 'had', 'having', 'do', 'does', 'did', 
            'doing', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'this', 'that'
        }

    def log(self, level: str, message: str):
        """Uniform logging interface."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] [{level.upper():<8}] ── {message}")

    def load_and_profile_file(self) -> bool:
        """Reads file data and computes structural metadata securely."""
        if not os.path.exists(self.file_path):
            self.log("critical", f"File Matrix Disconnected: '{self.file_path}' does not exist.")
            return False

        try:
            self.log("io", f"Opening safe read pipeline to target stream: '{self.file_path}'")
            with open(self.file_path, 'r', encoding='utf-8') as file:
                lines = file.readlines()
                
            self.metrics["total_lines"] = len(lines)
            self.raw_content = "".join(lines)
            
            # Character counts calculations
            self.metrics["char_with_spaces"] = len(self.raw_content)
            self.metrics["char_no_spaces"] = len(self.raw_content.replace(" ", "").replace("\n", "").replace("\r", ""))
            
            self.log("success", "Data stream loaded. Raw telemetry cached successfully.")
            return True

        except PermissionError:
            self.log("critical", "OS Exception: Insufficient security administrative clearance to read file.")
        except UnicodeDecodeError:
            self.log("critical", "Codec Error: Target file context is not valid UTF-8 plain text.")
        except Exception as e:
            self.log("critical", f"Unexpected structural panic: {str(e)}")
        return False

    def process_word_frequencies(self):
        """Tokenizes text blocks, cleans punctuation, and processes core distributions."""
        self.log("process", "Compiling regex filters. Stripping non-alphanumeric noise...")
        
        # Convert to lowercase and find words using regex boundary isolation
        all_words = re.findall(r'\b[a-zA-Z0-9_]+\b', self.raw_content.lower())
        self.metrics["total_words"] = len(all_words)

        # Filter out stopwords and numeric items to isolate high-value topical terms
        filtered_words = [
            word for word in all_words 
            if word not in self.stopwords and not word.isdigit() and len(word) > 1
        ]
        
        # Stream into Counter collection matrix
        self.word_frequencies = Counter(filtered_words)
        self.log("analytics", "Statistical frequency distributions mapped completely.")

    def render_analytics_dashboard(self, top_n: int = 10):
        """Compares and outputs processed metrics cleanly inside a data console."""
        print("\n" + "═" * 70)
        print("📊 TEXT METRICS & LINGUISTIC ANALYTICS REPORT".center(70))
        print("═" * 70)

        # Table 1: Structural Metadata Metrics
        meta_table = PrettyTable()
        meta_table.field_names = ["Structural Asset Property", "Calculated Telemetry Count"]
        meta_table.align["Structural Asset Property"] = "l"
        meta_table.align["Calculated Telemetry Count"] = "r"
        
        meta_table.add_row(["Total Document Lines", f"{self.metrics['total_lines']:,}"])
        meta_table.add_row(["Total Tokenized Words", f"{self.metrics['total_words']:,}"])
        meta_table.add_row(["Total Characters (Gross)", f"{self.metrics['char_with_spaces']:,}"])
        meta_table.add_row(["Total Characters (Net No Spaces)", f"{self.metrics['char_no_spaces']:,}"])
        print(meta_table)

        # Table 2: Word Frequency Distribution Density
        print("\n📈 TOP KEYWORD FREQUENCY DISTRIBUTION (STOPWORDS EXCLUDED)")
        freq_table = PrettyTable()
        freq_table.field_names = ["Rank", "Core Term Identity", "Occurrences Found", "Density Weight (%)"]
        freq_table.align["Core Term Identity"] = "l"
        freq_table.align["Occurrences Found"] = "r"
        freq_table.align["Density Weight (%)"] = "r"

        most_common = self.word_frequencies.most_common(top_n)
        total_words_count = self.metrics["total_words"]

        for rank, (word, count) in enumerate(most_common, start=1):
            # Calculate what percentage of total raw words this specific keyword represents
            density = (count / total_words_count * 100) if total_words_count > 0 else 0.0
            freq_table.add_row([f"#{rank}", word, f"{count:,}", f"{density:.2f}%"])

        print(freq_table)
        print("═" * 70 + "\n")


# ==========================================
# INTERACTIVE CONTROL PIPELINE RUNTIME
# ==========================================
def main():
    print("=" * 70)
    print(" 🛠️  ENTERPRISE TEXT ANALYSIS & DATA MINING INFRASTRUCTURE  🛠️ ".center(70, "■"))
    print("=" * 70)
    
    file_target = input("👉 Enter target text file path (e.g., sample.txt): ").strip()
    
    # Instantiate the processing pipeline
    analyzer = TextAnalyticsEngine(file_path=file_target)
    
    if analyzer.load_and_profile_file():
        analyzer.process_word_frequencies()
        
        # Ask user how deep they want the frequency matrix table to show
        try:
            depth_input = input("📊 Enter max keywords to rank in frequency table (Default: 10): ").strip()
            depth = int(depth_input) if depth_input else 10
            if depth <= 0: depth = 10
        except ValueError:
            depth = 10
            
        analyzer.render_analytics_dashboard(top_n=depth)
    else:
        print("\n❌ Pipeline execution canceled due to initialization errors.")

if __name__ == "__main__":
    main()