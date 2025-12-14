# 🚀 QUICK START GUIDE

## For Absolute Beginners

### Step 1: Navigate to Application
```bash
cd /Users/kieuvandoan/Documents/LearnMaster/Code/cv_jd_skill_matching/application
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

This will install:
- FastAPI (web framework)
- pdfplumber (PDF processing)
- torch & transformers (ML models)
- and more...

### Step 3: Run the Application
```bash
python run.py
```

You should see:
```
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║       🎯 CV-JD Skills Matcher Application               ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝

📍 URL: http://0.0.0.0:8000
📚 API Docs: http://0.0.0.0:8000/api/docs
```

### Step 4: Open Browser
Go to: **http://localhost:8000**

### Step 5: Upload Files
1. Click or drag & drop your **CV (PDF)**
2. Click or drag & drop your **JD (PDF)**
3. Click **"🚀 Match CV & JD"**
4. Wait for results (5-10 seconds)
5. View your match score and analysis!

---

## 📱 Features You'll See

### Upload Page
- Beautiful drag & drop interface
- File validation
- Progress indicator

### Results Page
- **Match Score**: 0-100% with animated gauge
- **Matched Skills**: Skills you have that match JD ✅
- **Missing Skills**: Skills JD wants but you lack ❌
- **Extra Skills**: Additional skills you have ➕
- **Recommendations**: AI-generated suggestions 💡

---

## 🔧 If Something Goes Wrong

### Error: "Model not found"
This is OK! The app has a **fallback mode** that uses simple keyword matching.

To use the full AI model:
1. First, train the model in the `training/` folder
2. Model should be at: `../training/outputs/checkpoints/ner/best_model.pt`

### Error: "Port already in use"
Someone else is using port 8000. Fix:
```bash
# Edit .env file and change port
PORT=8001

# Then run again
python run.py
```

### Error: "Module not found"
Reinstall dependencies:
```bash
pip install -r requirements.txt --force-reinstall
```

---

## 🧪 Test the API

### Method 1: Using Browser
Visit: http://localhost:8000/api/docs

This is interactive API documentation where you can:
- Try all endpoints
- See request/response formats
- Test directly in browser

### Method 2: Using curl
```bash
# Health check
curl http://localhost:8000/api/health

# Upload and match
curl -X POST "http://localhost:8000/api/match" \
  -F "cv_file=@/path/to/your/cv.pdf" \
  -F "jd_file=@/path/to/your/jd.pdf"
```

---

## 📂 Where Are My Files?

After uploading, files are temporarily stored in:
```
application/uploads/
```

Results are shown in browser and can be exported as JSON.

---

## 🎯 What to Do Next?

### Option 1: Use as-is (Fallback Mode)
- Works without trained model
- Uses simple keyword matching
- Good for testing

### Option 2: Load Trained Model (Recommended)
1. Go to `training/` folder
2. Train NER model (see training/README.md)
3. Model will auto-load on next app start
4. Get accurate AI-powered results!

---

## 🆘 Need Help?

1. **Check logs**: Look at `app.log` file
2. **API docs**: http://localhost:8000/api/docs
3. **README**: Read `application/README.md`
4. **Health check**: http://localhost:8000/api/health

---

## 💡 Pro Tips

### Tip 1: Keep App Running
Leave the terminal open while using the app in browser.

### Tip 2: Auto-reload
If you edit code, the app auto-reloads (when DEBUG=True).

### Tip 3: View Logs
Watch logs in real-time:
```bash
tail -f app.log
```

### Tip 4: Stop App
Press `CTRL+C` in terminal to stop.

---

## ✅ Checklist

- [ ] Installed dependencies
- [ ] Ran `python run.py`
- [ ] Opened http://localhost:8000
- [ ] Uploaded test CV and JD
- [ ] Viewed results
- [ ] Checked API docs
- [ ] Exported results

---

**Happy Matching! 🎉**

If everything works, you should see results in 5-10 seconds after clicking "Match"!

