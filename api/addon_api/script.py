from pathlib import Path

from .definitions import ScriptLanguage

class Script:
    def __init__(self, scriptName: str, language: ScriptLanguage = ScriptLanguage.JavaScript):
        self.scriptName = scriptName
        self.language = language
        self.path = "/scripts/"
        self._lines = []

    def set_subfolder(self, subfolder: str):
        self.path = f"/scripts/{subfolder}/"
    
    def add_line(self, line: str):
        """Add a single line to the script."""
        self._lines.append(line)
    
    def add_lines(self, lines: list):
        """Add multiple lines to the script."""
        self._lines.extend(lines)
    
    def add_script_from_file(self, file_path: str):
        """Add the content of a file to the script."""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
                self.add_script_from_string(content)
        except FileNotFoundError:
            print(f"Error: File '{file_path}' not found.")
        except Exception as e:
            print(f"Error reading file '{file_path}': {e}")
    
    def add_script_from_string(self, script_content: str):
        """Add the content of a string to the script."""
        lines = script_content.splitlines()
        self._lines.extend(lines)

    def clear(self):
        """Clear all script content."""
        self._lines.clear()
    
    def get_content(self) -> str:
        """Get the full script content as a string."""
        return '\n'.join(self._lines)
    
    def build(self, addon):
        namespace = self.scriptName + f".{self.language.value}"

        print(f"Compiling script: {namespace}")

        script_extension = ""
        if self.language == ScriptLanguage.JavaScript:
            script_extension = "js"
        elif self.language == ScriptLanguage.TypeScript:
            script_extension = "ts"
        else:
            raise ValueError(f"Unsupported language: {self.language}")

        script_path = Path(addon.bp_path + self.path)
        script_path.mkdir(parents=True, exist_ok=True)
        
        final_path = script_path / f'{self.scriptName}.{script_extension}'
        
        with open(final_path, 'w', encoding='utf-8') as file:
            file.write(f"// Script: {namespace}\n")
            file.write(f"// Language: {self.language.value}\n\n")
            
            if self._lines:
                file.write('\n'.join(self._lines))
            else:
                file.write(f"// Empty script: {self.scriptName}")
            
            print(f"Script saved to: {final_path}")
            print(f"Total lines written: {len(self._lines)}")

    def __len__(self):
        """Return the number of lines in the script."""
        return len(self._lines)
    
    def __str__(self):
        """String representation of the script."""
        return f"Script(name='{self.scriptName}', language={self.language.value}, lines={len(self._lines)})"