from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

app = FastAPI()

app.mount("/static", StaticFiles(directory="templates"), name="static")
templates = Jinja2Templates(directory="templates")

# Store the latest trigger tree data
trigger_tree_data = None


@app.get("/", response_class=HTMLResponse)
async def graph_page(request: Request):
    return templates.TemplateResponse("graph.html", {"request": request})


@app.post("/receive-trigger-tree")
async def receive_trigger_tree(request: Request):
    global trigger_tree_data
    data = await request.json()
    trigger_tree_data = data
    return {"status": "success", "message": "TriggerTree data received and processed"}


@app.get("/api/trigger-tree")
async def get_trigger_tree():
    if trigger_tree_data:
        return JSONResponse(trigger_tree_data)
    else:
        return JSONResponse({"error": "No trigger tree data available"})


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)