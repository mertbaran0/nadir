# NADIR - 44b. dal: acik dil modeli fikir kaynagi (K3). Bu dosyanin TAMAMINI tek bir Colab hucresine yapistirin.
# Calisma zamani: T4 GPU yeter. Drive'da Makale/dil_istek_44b.json olmali (bilgisayarda data/fikir/).
# Cikti: Makale/dil_cevap_44b.json = {bolge no: modelin ham cevabi}. Kesilirse yeniden calistirin: bitenler atlanir.
# Model turu bilmez; bolge numaralari karistirilmistir. Kabul yalniz motor kapisindan gelir.
import json, os, time
from google.colab import drive
drive.mount("/content/drive", force_remount=True)   # eski/yarim baglanti kaldiysa yeniden bagla
K = "/content/drive/MyDrive/Makale"
import subprocess, sys
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "bitsandbytes"], check=True)
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

MODEL = "Qwen/Qwen2.5-7B-Instruct"          # on kayit uygulama notu: 4-bit NF4, acgozlu
torch.manual_seed(0)
tok = AutoTokenizer.from_pretrained(MODEL)
q4 = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16)
mod = AutoModelForCausalLM.from_pretrained(MODEL, quantization_config=q4, device_map="cuda")

istek = json.load(open(K + "/dil_istek_44b.json", encoding="utf-8"))
yol = K + "/dil_cevap_44b.json"
cevap = json.load(open(yol, encoding="utf-8")) if os.path.exists(yol) else {}

SISTEM = ("You help a radio-astronomy anomaly search. A region of a dynamic spectrum (frequency bands x time) may contain "
          "a signal. You get: a grammar of 4 testable signal templates, a coarse significance map (rows = bands, row 00 = "
          "highest frequency; digits 0-9 = significance above noise, 0 = noise), and the raw fit gain of each template "
          "on this region (larger = fits better, but noise also gives gain). Choose at most 2 templates most likely to "
          "explain the signal. Reply with ONLY a JSON list of template names, e.g. [\"T2\", \"T1-\"].")
SABLON = "\n".join(f"{k}: {v}" for k, v in istek["sablonlar"].items())

for j, b in enumerate(istek["bolgeler"]):
    if str(b["bolge"]) in cevap:
        continue
    uyd = "\n".join(f"{k}: gain {v['kazanc']}, params {v['param']}" for k, v in b["uydurmalar"].items())
    kul = f"Templates:\n{SABLON}\n\nMap:\n{b['harita']}\n\nFit gains:\n{uyd}\n\nAnswer:"
    msg = [{"role": "system", "content": SISTEM}, {"role": "user", "content": kul}]
    metin = tok.apply_chat_template(msg, add_generation_prompt=True, tokenize=False)   # surumden bagimsiz: once metin
    g = tok(metin, return_tensors="pt", add_special_tokens=False)["input_ids"].to("cuda")
    with torch.no_grad():
        out = mod.generate(g, attention_mask=torch.ones_like(g), max_new_tokens=40, do_sample=False)
    cevap[str(b["bolge"])] = tok.decode(out[0, g.shape[1]:], skip_special_tokens=True)
    if j % 10 == 0:
        json.dump(cevap, open(yol, "w", encoding="utf-8"), ensure_ascii=False)
        print(j, cevap[str(b["bolge"])][:60], time.strftime("%H:%M:%S"), flush=True)
json.dump(cevap, open(yol, "w", encoding="utf-8"), ensure_ascii=False)
print("BITTI", len(cevap))
