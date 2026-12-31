import os
import json
from pathlib import Path

def gerar_sound_definitions(diretorio_audio, arquivo_saida="sound_definitions_completo.json"):
    """
    Gera sound_definitions para todos os arquivos de áudio encontrados
    
    Args:
        diretorio_audio (str): Caminho do diretório com os arquivos de áudio
        arquivo_saida (str): Nome do arquivo JSON de saída
    """
    
    # Dicionário para armazenar todas as definições
    sound_definitions = {}
    
    # Mapeamento de categorias baseado no tipo de som
    def determinar_categoria(caminho):
        caminho_str = str(caminho).lower()
        
        if 'reload' in caminho_str:
            return 'reload'
        elif 'weapon' in caminho_str or 'blaster' in caminho_str:
            return 'weapon'
        elif 'mob' in caminho_str or 'mob.' in caminho_str:
            return 'neutral'
        elif 'block' in caminho_str:
            return 'block'
        elif 'dimension' in caminho_str:
            return 'neutral'
        elif 'magic' in caminho_str:
            return 'neutral'
        elif 'record' in caminho_str:
            return 'record'
        else:
            return 'neutral'  # Categoria padrão
    
    # Mapeamento de distância mínima baseado no tipo
    def determinar_min_distance(caminho):
        caminho_str = str(caminho).lower()
        
        if 'mobjira' in caminho_str or 'mothra' in caminho_str:
            return 200.0
        elif 'crysodrakon' in caminho_str or 'skotodrakon' in caminho_str:
            return 100.0
        elif 'kraken' in caminho_str:
            return 50.0
        elif 'explosion' in caminho_str or 'explode' in caminho_str:
            return 100.0
        elif 'record' in caminho_str:
            return 55.0
        else:
            return 20.0  # Distância padrão
    
    # Função para processar arquivos e criar definições
    def processar_arquivo(caminho_arquivo):
        # Converte o caminho para usar forward slashes e substitui 'assets' por 'sounds'
        caminho_relativo = str(caminho_arquivo).replace('\\', '/')
        
        # Remove a extensão e substitui 'assets' por 'sounds'
        nome_sem_extensao = os.path.splitext(caminho_relativo)[0]
        nome_som = nome_sem_extensao.replace('assets/', 'sounds/', 1)
        
        # Gera um nome único para a definição
        nome_definicao = gerar_nome_definicao(caminho_arquivo)
        
        # Determina categoria e distância
        categoria = determinar_categoria(caminho_arquivo)
        min_distance = determinar_min_distance(caminho_arquivo)
        
        # Cria a definição - SEM EXTENSÃO
        definicao = {
            "category": categoria,
            "min_distance": min_distance,
            "sounds": [nome_som]  # Já está sem extensão
        }
        
        return nome_definicao, definicao
    
    def gerar_nome_definicao(caminho):
        caminho_str = str(caminho).lower()
        nome = os.path.splitext(os.path.basename(caminho))[0]
        
        # Tenta usar padrões existentes do JSON fornecido
        if '44magnum' in caminho_str:
            return "weapon.44magnum"
        elif 'aa-12' in caminho_str:
            return "weapon.aa_12shoot"
        elif 'ak47' in caminho_str:
            return "weapon.ak47shoot"
        elif 'ak74' in caminho_str:
            return "weapon.ak74shoot"
        elif 'barrett' in caminho_str:
            return "weapon.barrettshoot"
        elif 'deserteagle' in caminho_str:
            return "weapon.deserteagleshoot"
        elif 'dragunov' in caminho_str:
            return "weapon.dragunovshoot"
        elif 'glock' in caminho_str:
            return "weapon.glockshoot"
        elif 'grenade' in caminho_str or 'rpg' in caminho_str or 'at4' in caminho_str:
            return "weapon.grenadelaunchershoot"
        elif 'chainsaw' in caminho_str:
            return "weapon.chainsaw"
        elif 'minigun' in caminho_str:
            return "weapon.minigun"
        elif 'reload' in caminho_str:
            # Remove 'reload' do nome para ficar mais limpo
            nome_limpo = nome.lower().replace('reload', '')
            if nome_limpo:
                return f"weapon.reload_{nome_limpo}"
            else:
                return "weapon.reload"
        elif 'mob' in caminho_str or 'mob.' in caminho_str:
            partes = caminho_str.split('/')
            if len(partes) > 2:
                mob_nome = partes[-2] if len(partes) > 2 else partes[-1]
                return f"mob.{mob_nome}.{nome}"
        else:
            # Gera um nome baseado no nome do arquivo
            nome_clean = nome.lower().replace(' ', '_').replace('-', '_')
            return f"weapon.{nome_clean}"
        
        # Fallback
        nome_clean = nome.lower().replace(' ', '_').replace('-', '_')
        return f"weapon.{nome_clean}"
    
    # Lista todos os arquivos de áudio
    extensoes_audio = {'.mp3', '.ogg', '.wav'}
    arquivos_audio = []
    
    print(f"Analisando diretório: {diretorio_audio}")
    print("=" * 60)
    
    try:
        for raiz, pastas, arquivos in os.walk(diretorio_audio):
            for arquivo in arquivos:
                if any(arquivo.lower().endswith(ext) for ext in extensoes_audio):
                    caminho_completo = os.path.join(raiz, arquivo)
                    arquivos_audio.append(Path(caminho_completo))
        
        print(f"Encontrados {len(arquivos_audio)} arquivos de áudio")
        print("-" * 60)
        
        # Processa cada arquivo
        for i, caminho in enumerate(arquivos_audio, 1):
            try:
                nome_def, definicao = processar_arquivo(caminho)
                
                # Evita duplicatas
                if nome_def not in sound_definitions:
                    sound_definitions[nome_def] = definicao
                    print(f"{i}. OK: {nome_def}")
                else:
                    # Adiciona som à definição existente
                    if 'sounds' in sound_definitions[nome_def]:
                        if isinstance(sound_definitions[nome_def]['sounds'], list):
                            if definicao['sounds'][0] not in sound_definitions[nome_def]['sounds']:
                                sound_definitions[nome_def]['sounds'].append(definicao['sounds'][0])
                                print(f"{i}. OK (adicional): {nome_def}")
                
            except Exception as e:
                print(f"{i}. ERRO: {caminho} - {e}")
        
        # Cria o JSON completo
        resultado = {
            "format_version": "1.14.0",
            "sound_definitions": sound_definitions
        }
        
        # Salva o arquivo JSON
        with open(arquivo_saida, 'w', encoding='utf-8') as f:
            json.dump(resultado, f, indent=2, ensure_ascii=False)
        
        print("=" * 60)
        print(f"✅ Sound definitions geradas com sucesso!")
        print(f"📄 Arquivo salvo: {arquivo_saida}")
        print(f"🎵 Total de definições: {len(sound_definitions)}")
        
        # Estatísticas
        total_sons = 0
        for definicao in sound_definitions.values():
            if isinstance(definicao['sounds'], list):
                total_sons += len(definicao['sounds'])
            else:
                total_sons += 1
        print(f"🔊 Total de sons mapeados: {total_sons}")
        
        return resultado
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        return None

def gerar_versao_simplificada(diretorio_audio, arquivo_saida="sound_definitions_simplificado.json"):
    """
    Versão simplificada que gera definições com nomes baseados no nome do arquivo
    """
    sound_definitions = {}
    extensoes_audio = {'.mp3', '.ogg', '.wav'}
    
    print(f"\nGerando versão simplificada...")
    print("-" * 60)
    
    try:
        for raiz, pastas, arquivos in os.walk(diretorio_audio):
            for arquivo in arquivos:
                if any(arquivo.lower().endswith(ext) for ext in extensoes_audio):
                    caminho = os.path.join(raiz, arquivo)
                    caminho_rel = str(Path(caminho)).replace('\\', '/')
                    
                    # Remove a extensão e substitui 'assets' por 'sounds'
                    nome_sem_extensao = os.path.splitext(caminho_rel)[0]
                    nome_som = nome_sem_extensao.replace('assets/', 'sounds/', 1)
                    
                    # Remove extensão para o nome da definição
                    nome_def = os.path.splitext(os.path.basename(arquivo))[0].lower()
                    nome_def = nome_def.replace(' ', '_').replace('-', '_')
                    
                    # Adiciona prefixo baseado no diretório
                    if 'reload' in caminho:
                        # Remove 'reload' do nome para ficar mais limpo
                        nome_limpo = nome_def.replace('reload', '')
                        if nome_limpo:
                            nome_def = f"weapon.reload_{nome_limpo}"
                        else:
                            nome_def = f"weapon.reload"
                    elif 'mob' in caminho or 'mob.' in caminho:
                        nome_def = f"mob.{nome_def}"
                    else:
                        nome_def = f"weapon.{nome_def}"
                    
                    # Remove sufixos redundantes
                    if nome_def.endswith('_shoot'):
                        nome_def = nome_def.replace('_shoot', 'shoot')
                    
                    sound_definitions[nome_def] = {
                        "category": "neutral",
                        "min_distance": 20.0,
                        "sounds": [nome_som]  # SEM EXTENSÃO
                    }
        
        resultado = {
            "format_version": "1.14.0",
            "sound_definitions": sound_definitions
        }
        
        with open(arquivo_saida, 'w', encoding='utf-8') as f:
            json.dump(resultado, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Versão simplificada salva em: {arquivo_saida}")
        print(f"🎵 Total: {len(sound_definitions)} definições")
        
        return resultado
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        return None

# Script principal
if __name__ == "__main__":
    # Diretório com os arquivos de áudio
    diretorio = "assets/desnoguns-sounds"
    
    print("🎵 GERADOR DE SOUND DEFINITIONS")
    print("=" * 60)
    
    # Gera a versão completa (com mapeamento inteligente)
    resultado_completo = gerar_sound_definitions(diretorio, "sound_definitions_completo.json")
    
    # Gera a versão simplificada
    resultado_simplificado = gerar_versao_simplificada(diretorio, "sound_definitions_simplificado.json")
    
    print("\n" + "=" * 60)
    print("🎉 Processo concluído!")
    print("📁 Arquivos gerados:")
    print("  • sound_definitions_completo.json  - Com mapeamento inteligente")
    print("  • sound_definitions_simplificado.json - Mapeamento simples")