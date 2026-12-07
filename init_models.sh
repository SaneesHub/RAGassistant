#!/bin/bash
echo "Ожидание запуска Ollama..."
sleep 5

echo "Загрузка модели эмбеддингов nomic-embed-text..."
docker exec -it rag_ollama ollama pull nomic-embed-text

echo "Загрузка генеративной модели Qwen 2.5 (7B)..."
docker exec -it rag_ollama ollama pull qwen2.5:7b-instruct-q4_K_M

echo "Инициализация завершена."