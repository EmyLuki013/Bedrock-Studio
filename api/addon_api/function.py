from pathlib import Path
import json

class Function:
    def __init__(self, funcName: str, add_to_tick: bool = False):
        self.funcName = funcName
        self.path = "/functions/"
        self.commands = []
        self.add_to_tick = add_to_tick
        self.subfolder = None

    def set_subfolder(self, subfolder: str):
        self.path = f"/functions/{subfolder}/"
        self.subfolder = subfolder
    
    def add_command(self, command: str):
        self.commands.append(command)

    def add_commands(self, commands: list):
        for command in commands:
            self.add_command(command)

    def build(self, addon):
        namespace = self.funcName + ".mcfunction"

        print(f"Compilando function: {namespace}")

        function_path = Path(addon.bp_path + self.path)
        function_path.mkdir(parents=True, exist_ok=True)
        with open(function_path / f'{self.funcName}.mcfunction', 'w') as file:
            file.write("\n".join(self.commands))
            print(f"Function salva em: {function_path / f'{self.funcName}.mcfunction'}")
        
        if self.add_to_tick:
            print(f"Adicionando {namespace} ao tick.json")
            tick_path = Path(addon.bp_path + "/functions/tick.json")
            if tick_path.exists():
                with open(tick_path, 'r') as file:
                    tick_data = json.load(file)
            else:
                tick_data = {"values": []}
            
            tick_data["values"].append(self.subfolder + "/" + self.funcName if self.subfolder else self.funcName)

            with open(tick_path, 'w') as file:
                json.dump(tick_data, file, indent=4)
                print(f"{namespace} adicionado ao tick.json com sucesso!")
