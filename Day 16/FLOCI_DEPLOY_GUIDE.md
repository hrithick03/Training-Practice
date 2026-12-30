# Floci (Local Azure) Deployment Cheat Sheet

Use this guide whenever you want to containerize a FastAPI app and deploy it to **Floci Azure Container Apps** locally.

---

## 1. Start Floci (`docker-compose.yaml`)
Make sure `floci-azure` is running with `FLOCI_AZ_SERVICES_CONTAINER_APPS_MOCKED: "false"` and `/var/run/docker.sock` mounted:

```yaml
services:
  floci-azure:
    image: floci/floci-az:latest
    container_name: floci-azure
    ports:
      - "4577:4577"
    volumes:
      - ./data:/app/data
      - /var/run/docker.sock:/var/run/docker.sock
    environment:
      FLOCI_AZ_SERVICES_CONTAINER_APPS_MOCKED: "false"
      FLOCI_AZ_STORAGE_MODE: hybrid
```

Start it in WSL:
```bash
docker compose up -d
```

---

## 2. Standard `Dockerfile` for Any FastAPI App
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["python", "app.py"]
```

Build your image in WSL:
```bash
docker build -t my-app:latest .
```

### (Optional) Tag & Push to Floci ACR (`localhost:5002`)
```bash
docker tag my-app:latest localhost:5002/studentregistry/my-app:v1
docker push localhost:5002/studentregistry/my-app:v1
```
Then pass `-ImageName "localhost:5002/studentregistry/my-app:v1"` in Step 3.

---

## 3. Deploy to Floci Container Apps (1 Command)
From PowerShell in `d:\Python`, run:

```powershell
.\deploy_to_floci.ps1 -AppName "student-management" -ImageName "student-management-api:latest" -Port 8000
```

---

## 4. Check Port & Test
In WSL:
```bash
docker ps
```
Look at the `0.0.0.0:<PORT>->8000/tcp` column, then open:
- `http://localhost:<PORT>/docs`
