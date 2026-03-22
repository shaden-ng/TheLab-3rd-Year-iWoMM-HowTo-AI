from fastapi import FastAPI

app = FastAPI()

wakeword_detected = False

@app.get("/wakeword")
def get_wakeword():
    global wakeword_detected

    if wakeword_detected:
        wakeword_detected = False
        return {"detected": True}
    return {"detected": False}

@app.get("/trigger")
def trigger():
    global wakeword_detected
    wakeword_detected = True
    return {"status": "triggered"}