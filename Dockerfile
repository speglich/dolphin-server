FROM nvidia/cuda:12.9.1-cudnn-devel-oraclelinux9

RUN yum install -y git-lfs git && \
    yum clean all

WORKDIR /app

RUN git clone https://github.com/ByteDance/Dolphin.git .
RUN git lfs install

RUN yum install -y python3-pip && \
    yum clean all


RUN pip3 install --no-cache-dir -r requirements.txt && \
    pip3 install --no-cache-dir fastapi "uvicorn[standard]" python-multipart

RUN huggingface-cli download ByteDance/Dolphin --local-dir ./hf_model

#  install ffmpeg libsm6 libxext6
RUN yum install mesa-libGL && \
    yum clean all

COPY api_server.py .

EXPOSE 8000

CMD ["uvicorn", "api_server:app", "--host", "0.0.0.0", "--port", "8000"]
