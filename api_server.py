import os
import shutil
import tempfile
import zipfile
from typing import Optional

# Importações necessárias do FastAPI
from fastapi import FastAPI, File, UploadFile, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse, Response

# Importando as classes e funções necessárias dos scripts do Dolphin
from demo_page_hf import DOLPHIN, process_document
from utils.utils import setup_output_dirs

# --- Inicialização do Modelo (executado uma vez no início) ---
model_path = "./hf_model"
print("Carregando o modelo Dolphin...")
dolphin_model = DOLPHIN(model_path)
print("Modelo carregado com sucesso!")
# ----------------------------------------------------------------

app = FastAPI()

# Função de limpeza que será executada em segundo plano
def cleanup_directory(path: str):
    """Remove o diretório e seu conteúdo."""
    print(f"Limpando o diretório temporário: {path}")
    shutil.rmtree(path)

@app.get("/health")
async def health() -> Response:
    """Verifica se o servidor está ativo."""
    return Response(status_code=200)

@app.post("/process-document/")
async def process_document_endpoint(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    """
    Recebe um arquivo (imagem ou PDF), o processa com o Dolphin,
    e retorna um arquivo .zip com os resultados estruturados.
    """
    # 1. Cria um diretório temporário sem usar o 'with'
    temp_dir = tempfile.mkdtemp()

    # Adiciona a tarefa de limpeza para ser executada APÓS a resposta ser enviada
    background_tasks.add_task(cleanup_directory, temp_dir)

    try:
        file_path = os.path.join(temp_dir, file.filename)

        # 2. Salva o arquivo enviado
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # 3. Define e cria os diretórios de saída
        results_dir = os.path.join(temp_dir, "results")
        setup_output_dirs(results_dir)

        # 4. Processa o documento
        print(f"Processando o arquivo: {file.filename}")
        process_document(
            document_path=file_path,
            model=dolphin_model,
            save_dir=results_dir,
            max_batch_size=16
        )
        print("Processamento concluído.")

        # 5. Compacta os resultados
        zip_path = os.path.join(temp_dir, "results.zip")
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, _, files in os.walk(results_dir):
                for file_to_zip in files:
                    full_path = os.path.join(root, file_to_zip)
                    arcname = os.path.relpath(full_path, results_dir)
                    zipf.write(full_path, arcname)

        print(f"Resultados compactados. Enviando o arquivo: {zip_path}")
        # 6. Retorna o arquivo .zip para o cliente
        return FileResponse(path=zip_path, media_type='application/zip', filename='dolphin_results.zip')

    except Exception as e:
        # Se ocorrer um erro, ainda tentamos limpar
        print(f"Ocorreu um erro: {e}")
        return JSONResponse(status_code=500, content={"message": f"Erro ao processar o documento: {str(e)}"})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)