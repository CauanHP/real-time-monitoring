# Real-time Monitoring and Alerting System

Um sistema avançado de monitoramento em tempo real com alertas inteligentes, dashboards interativos e comunicação WebSocket, demonstrando expertise em DevOps, observabilidade e arquitetura de sistemas distribuídos.

## 🚀 Características

- **Monitoramento em Tempo Real** de métricas do sistema
- **Alertas Inteligentes** com múltiplos canais de notificação
- **WebSocket** para atualizações em tempo real
- **Dashboard Interativo** com Streamlit
- **Múltiplos Canais de Notificação** (Email, Slack, Webhook, SMS)
- **Armazenamento de Métricas** com Redis
- **Análise Histórica** de dados
- **API RESTful** completa
- **Sistema de Cooldown** para evitar spam de alertas
- **Métricas Personalizadas** e business metrics

## 🏗️ Arquitetura

```
app/
├── services/
│   ├── monitoring_service.py    # Coleta de métricas do sistema
│   ├── alerting_service.py      # Sistema de alertas
│   └── metrics_collector.py     # Coletor de métricas
├── core/
│   ├── websocket_manager.py     # Gerenciamento de WebSockets
│   └── config.py               # Configurações
└── api/                        # Endpoints da API
```

## 🛠️ Tecnologias

- **FastAPI** - API RESTful moderna
- **WebSocket** - Comunicação em tempo real
- **Redis** - Cache e armazenamento de métricas
- **Streamlit** - Dashboard interativo
- **Plotly** - Visualizações em tempo real
- **psutil** - Métricas do sistema
- **Celery** - Tarefas assíncronas
- **PostgreSQL** - Banco de dados principal
- **Prometheus** - Métricas e monitoramento

## 📦 Instalação

1. Clone o repositório:
```bash
git clone <repository-url>
cd real-time-monitoring
```

2. Crie um ambiente virtual:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows
```

3. Instale as dependências:
```bash
pip install -r requirements.txt
```

4. Configure as variáveis de ambiente:
```bash
cp .env.example .env
# Edite o arquivo .env com suas configurações
```

## 🚀 Uso

### 1. Iniciar o Sistema de Monitoramento

```bash
# Iniciar a API
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Em outro terminal, iniciar o dashboard
streamlit run dashboard.py --server.port 8501
```

### 2. Acessar os Serviços

- **API**: http://localhost:8000/docs
- **Dashboard**: http://localhost:8501
- **WebSocket Metrics**: ws://localhost:8000/ws/metrics
- **WebSocket Alerts**: ws://localhost:8000/ws/alerts

## 📊 Funcionalidades

### 1. Monitoramento de Sistema
- **CPU**: Uso, frequência, load average
- **Memória**: RAM, swap, uso percentual
- **Disco**: Espaço usado, I/O, performance
- **Rede**: Tráfego, conexões, latência
- **Processos**: Top processos, contagem
- **Sistema**: Uptime, boot time, informações gerais

### 2. Sistema de Alertas
- **Regras Configuráveis**: Thresholds personalizáveis
- **Múltiplos Canais**: Email, Slack, Webhook, SMS
- **Severidades**: Critical, Warning, Info
- **Cooldown**: Prevenção de spam de alertas
- **Acknowledgment**: Sistema de reconhecimento
- **Histórico**: Armazenamento de alertas

### 3. Dashboard em Tempo Real
- **Métricas ao Vivo**: Atualizações automáticas
- **Gráficos Interativos**: Plotly charts
- **Gauges**: Indicadores visuais
- **Alertas Ativos**: Lista de alertas em tempo real
- **Dados Históricos**: Análise de tendências
- **Configurações**: Ajuste de thresholds

### 4. WebSocket em Tempo Real
- **Conexões Persistentes**: Comunicação bidirecional
- **Broadcasting**: Envio para múltiplos clientes
- **Canais**: Sistema de subscrição
- **Ping/Pong**: Verificação de conexões
- **Cleanup**: Limpeza automática de conexões mortas

## 🎯 Casos de Uso

### Monitoramento de Servidores
- Monitoramento de infraestrutura
- Detecção de problemas de performance
- Alertas proativos
- Análise de capacidade

### Monitoramento de Aplicações
- Métricas de aplicação
- Performance de APIs
- Taxa de erro
- Tempo de resposta

### Monitoramento de Negócio
- Métricas de negócio
- KPIs em tempo real
- Alertas de SLA
- Análise de tendências

## 📈 Exemplos de Uso

### 1. Configurar Alertas

```python
from app.services.alerting_service import AlertingService

alerting_service = AlertingService()

# Adicionar regra de alerta
await alerting_service.add_alert_rule("high_cpu", {
    "condition": "cpu.usage_percent > 90",
    "severity": "critical",
    "channels": ["email", "slack"],
    "cooldown": 300,
    "message": "Critical CPU usage detected"
})
```

### 2. Conectar via WebSocket

```javascript
// JavaScript client
const ws = new WebSocket('ws://localhost:8000/ws/metrics');

ws.onmessage = function(event) {
    const data = JSON.parse(event.data);
    console.log('Metrics update:', data);
};

ws.onopen = function() {
    console.log('Connected to metrics WebSocket');
};
```

### 3. Obter Métricas Atuais

```python
import requests

# Obter métricas atuais
response = requests.get('http://localhost:8000/metrics/current')
metrics = response.json()

print(f"CPU Usage: {metrics['metrics']['cpu']['usage_percent']}%")
print(f"Memory Usage: {metrics['metrics']['memory']['usage_percent']}%")
```

### 4. Configurar Notificações

```python
# Configurar notificação por email
email_config = {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "alerts@yourcompany.com",
    "recipient_email": "admin@yourcompany.com"
}

# Configurar notificação Slack
slack_config = {
    "webhook_url": "https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK",
    "channel": "#alerts"
}
```

## 🔧 Configuração Avançada

### Variáveis de Ambiente

```env
# Database
DATABASE_URL=postgresql://user:password@localhost/monitoring

# Redis
REDIS_URL=redis://localhost:6379

# Security
SECRET_KEY=your-secret-key-here

# Email
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-password

# Slack
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...

# Monitoring
MONITORING_INTERVAL=5
ALERT_COOLDOWN=300
DATA_RETENTION_DAYS=30
```

### Configuração de Alertas

```python
# Configurar thresholds
alerting_service.set_alert_threshold("cpu_usage", 85.0)
alerting_service.set_alert_threshold("memory_usage", 90.0)
alerting_service.set_alert_threshold("disk_usage", 95.0)
```

### Métricas Personalizadas

```python
# Adicionar métricas de negócio
business_metrics = {
    "active_users": 1500,
    "transactions_per_minute": 45,
    "revenue": 12500.50,
    "conversion_rate": 3.2
}

await monitoring_service.store_business_metrics(business_metrics)
```

## 🧪 Testes

```bash
# Executar testes
pytest tests/

# Com cobertura
pytest --cov=app tests/

# Testes específicos
pytest tests/test_monitoring_service.py
pytest tests/test_alerting_service.py
```

## 📊 Métricas e Performance

### Métricas Coletadas
- **Sistema**: CPU, Memória, Disco, Rede
- **Aplicação**: Requests, Response time, Error rate
- **Negócio**: Users, Transactions, Revenue
- **Infraestrutura**: Connections, Queues, Cache

### Performance
- Coleta de métricas a cada 5 segundos
- WebSocket com latência < 100ms
- Suporte a 1000+ conexões simultâneas
- Armazenamento de 30 dias de histórico

## 🚀 Deploy

### Docker

```bash
# Build da imagem
docker build -t real-time-monitoring .

# Executar container
docker run -p 8000:8000 -p 8501:8501 real-time-monitoring
```

### Docker Compose

```yaml
version: '3.8'
services:
  monitoring:
    build: .
    ports:
      - "8000:8000"
      - "8501:8501"
    environment:
      - REDIS_URL=redis://redis:6379
      - DATABASE_URL=postgresql://user:password@postgres:5432/monitoring
    depends_on:
      - redis
      - postgres
  
  redis:
    image: redis:alpine
    ports:
      - "6379:6379"
  
  postgres:
    image: postgres:13
    environment:
      POSTGRES_DB: monitoring
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
    ports:
      - "5432:5432"
```

### Kubernetes

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: monitoring-system
spec:
  replicas: 3
  selector:
    matchLabels:
      app: monitoring
  template:
    metadata:
      labels:
        app: monitoring
    spec:
      containers:
      - name: monitoring
        image: real-time-monitoring:latest
        ports:
        - containerPort: 8000
        - containerPort: 8501
        env:
        - name: REDIS_URL
          value: "redis://redis-service:6379"
```

## 📚 Documentação

- **API Docs**: http://localhost:8000/docs
- **WebSocket Docs**: http://localhost:8000/ws/docs
- **Streamlit Docs**: https://docs.streamlit.io

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para detalhes.

## 👨‍💻 Autor

[Seu Nome] - [seu.email@exemplo.com]

## 🙏 Agradecimentos

- FastAPI por um framework incrível
- Streamlit por dashboards interativos
- Redis por performance e confiabilidade
- Plotly por visualizações incríveis

