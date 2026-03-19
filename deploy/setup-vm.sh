#!/bin/bash
# ============================================
# Zaine OS — Setup Script para Oracle Cloud VM
# ============================================
# Rodar na VM após SSH:
#   curl -fsSL https://raw.githubusercontent.com/khaledhazime/paperclip/zaineos/deploy/setup-vm.sh | bash

set -e

echo "=== Zaine OS — Configurando VM ==="

# 1. Atualizar sistema
echo "[1/6] Atualizando sistema..."
sudo apt-get update -y
sudo apt-get upgrade -y

# 2. Instalar Docker
echo "[2/6] Instalando Docker..."
if ! command -v docker &> /dev/null; then
    curl -fsSL https://get.docker.com | sh
    sudo usermod -aG docker $USER
    echo "Docker instalado. Faça logout e login para ativar o grupo docker."
fi

# 3. Instalar Docker Compose plugin
echo "[3/6] Instalando Docker Compose..."
sudo apt-get install -y docker-compose-plugin

# 4. Clonar repositório
echo "[4/6] Clonando Zaine OS..."
if [ ! -d "$HOME/zaineos" ]; then
    git clone -b zaineos https://github.com/khaledhazime/paperclip.git $HOME/zaineos
else
    cd $HOME/zaineos && git pull origin zaineos
fi

# 5. Gerar segredos se não existem
echo "[5/6] Configurando ambiente..."
cd $HOME/zaineos

if [ ! -f .env ]; then
    cp .env.production.example .env
    # Gerar senhas automaticamente
    DB_PASS=$(openssl rand -hex 16)
    AUTH_SECRET=$(openssl rand -hex 32)
    sed -i "s/GERAR_SENHA_FORTE_AQUI/$DB_PASS/" .env
    sed -i "s/GERAR_COM_OPENSSL_RAND_HEX_32/$AUTH_SECRET/" .env
    echo ""
    echo "================================================"
    echo "  ATENÇÃO: Edite o arquivo .env com suas credenciais!"
    echo "  nano $HOME/zaineos/.env"
    echo ""
    echo "  Preencha:"
    echo "  - CLOUDFLARE_TUNNEL_TOKEN"
    echo "  - ANTHROPIC_API_KEY"
    echo "  - DW_USER e DW_PASSWORD"
    echo "  - PUBLIC_URL"
    echo "================================================"
    echo ""
else
    echo ".env já existe, mantendo configuração atual."
fi

# 6. Criar diretório de agentes
echo "[6/6] Criando estrutura de agentes..."
mkdir -p agents/{ceo,cfo,coo,cco,juridico,rh,assistente}/{tools,data}

echo ""
echo "=== Setup concluído! ==="
echo ""
echo "Próximos passos:"
echo "  1. Edite .env:        nano $HOME/zaineos/.env"
echo "  2. Suba os containers: cd $HOME/zaineos && docker compose -f docker-compose.production.yml up -d --build"
echo "  3. Acompanhe logs:     docker compose -f docker-compose.production.yml logs -f"
echo ""
