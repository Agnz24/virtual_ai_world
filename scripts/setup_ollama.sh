#!/bin/bash
# Setup script for Ollama integration with Gemma 2B

echo "🤖 Setting up Ollama for Virtual AI World"
echo "=========================================="

# Check if Ollama is installed
if ! command -v ollama &> /dev/null; then
    echo "Installing Ollama..."
    curl -fsSL https://ollama.ai/install.sh | sh
else
    echo "✅ Ollama already installed"
fi

# Start Ollama service
echo "Starting Ollama service..."
ollama serve &
sleep 5

# Pull the required model: Gemma 2B
echo "📥 Downloading Gemma 2B (your selected model)..."
ollama pull gemma:2b

# (Optional) Add other useful models
# echo "📥 Downloading CodeLlama 7B (for code tasks)..."
# ollama pull codellama:7b

# Test the installation
echo "🧪 Testing Ollama installation with Gemma 2B..."
response=$(ollama run gemma:2b "Hello, please respond with 'Ollama is working correctly' if you can understand this.")
echo "Test response: $response"

if [[ $response == *"working correctly"* ]]; then
    echo "✅ Ollama setup complete and working!"
else
    echo "⚠️ Ollama may not be working correctly. Please check the installation or logs."
fi

echo ""
echo "🎉 Setup complete! Your Virtual AI World can now use Gemma 2B."
echo "Available models:"
ollama list
