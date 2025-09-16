# Dolphin API Server

This project provides a scalable, containerized FastAPI server to expose the Dolphin model as a web endpoint. It allows you to process document images and PDFs by sending files via a POST request and receiving a .zip file containing the structured results (JSON, Markdown, and extracted figures).

The server is built using Docker and is designed for easy, scalable deployment in any environment that supports containers and GPUs.

## Features

* Robust API: Exposes the Dolphin model through a simple and efficient FastAPI endpoint.

* File Upload: Accepts document files (images like JPEG, PNG, and PDFs) via a standard POST request.

* Structured Output: Returns a .zip file containing:

    * recognition_json/: Detailed JSON output with element labels, bounding boxes, and parsed text.

    * markdown/: A clean Markdown representation of the document.

    * markdown/figures/: Any figures extracted from the document.

* Containerized: A comprehensive Dockerfile is provided to build a self-contained image with all dependencies and the model included.

* Scalable: Built with scalability in mind, ready to be deployed on orchestration platforms like Kubernetes.

## Prerequisites
* Docker: You must have Docker installed with support for the NVIDIA Container Toolkit to enable GPU access.

* NVIDIA GPU: A CUDA-enabled NVIDIA GPU is required to run the model.

## Quick Start

1. Clone the Repository

```bash
git clone <repository_url>
cd dolphin-server
```

2. Build the Docker Image

Navigate to the directory containing your api_server.py and Dockerfile and run the build command. This may take some time as it will download the base image, clone the repository, install dependencies, and download the model.

```bash
docker build -t dolphin-server .
```

3. Run the Docker Container

Once the image is built, run it using the following command. The --gpus all flag is essential for providing the container with access to the host's GPU.

```Bash
docker run --gpus all -p 8000:8000 -d --name dolphin-api dolphin-server
```

* `--gpus all`: Allocates all available GPUs to the container.

* `-p 8000:8000`: Maps port 8000 on your local machine to port 8000 in the container.

* `-d`: Runs the container in detached mode (in the background).

* `--name dolphin-api`: Assigns a convenient name to the container.

## Use the Endpoint

Your Dolphin API server is now running! You can send a POST request to http://localhost:8000/process-document/ with the document you want to process.

```python
import requests
import os

# The URL of the endpoint
url = "http://localhost:8000/process-document/"

# The path to the file you want to process
file_path = "/path/to/your/document.jpeg"

# Send the request
with open(file_path, "rb") as f:
    files = {"file": (os.path.basename(file_path), f)}
    response = requests.post(url, files=files)

# Save the resulting .zip file
if response.status_code == 200:
    with open("result.zip", "wb") as f:
        f.write(response.content)
    print("Success! Results saved to result.zip")
else:
    print(f"Error: {response.status_code}")
    print(response.json())
```