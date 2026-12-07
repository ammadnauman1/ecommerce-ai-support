import io, json, os, time
import numpy as np, pandas as pd, streamlit as st, librosa
import tensorflow as tf
from core import predict_proba, accuracy, learn_new_class

SR, DUR = 22050, 5
HEADS = "heads"
os.makedirs(HEADS, exist_ok=True)
st.set_page_config(page_title="Adaptive Sound Monitor", layout="wide")


@st.cache_resource
def load_base():
    model = tf.keras.models.load_model("sound_model.keras")
    ext = tf.keras.models.Model(model.input, model.get_layer("gap").output)
    W, b = model.get_layer("head").get_weights()
    z = np.load("embeddings.npz", allow_pickle=True)
    return ext, W, b, {k: z[k] for k in z.files}


ext, W0, b0, emb = load_base()


def save_state():
    S = st.session_state.S
    np.savez(f"{HEADS}/state.npz", W=S["W"], b=S["b"], names=np.array(S["names"]),
             ex=S["ex"], ey=S["ey"])
    json.dump(st.session_state.versions, open(f"{HEADS}/versions.json", "w"), indent=1)


if "S" not in st.session_state:
    if os.path.exists(f"{HEADS}/state.npz"):
        z = np.load(f"{HEADS}/state.npz", allow_pickle=True)
        st.session_state.S = dict(W=z["W"], b=z["b"], names=[str(n) for n in z["names"]],
                                  ex=z["ex"], ey=z["ey"])
        st.session_state.versions = json.load(open(f"{HEADS}/versions.json"))
    else:
        st.session_state.S = dict(W=W0, b=b0, names=[str(c) for c in emb["classes"]],
                                  ex=np.zeros((0, W0.shape[0]), np.float32), ey=np.zeros(0, int))
        st.session_state.versions = [dict(
            version=1, time=time.strftime("%H:%M:%S"), new_sound="(base ESC-50)",
            old_acc=round(accuracy(emb["Xte"], emb["yte"], W0, b0), 4), new_acc=None, accepted=True)]
        save_state()
    st.session_state.log = []
    st.session_state.clips = []

S = st.session_state.S


def wave(data):
    y, _ = librosa.load(io.BytesIO(data), sr=SR, duration=DUR)
    return np.pad(y, (0, max(0, SR * DUR - len(y))))


def mel(y):
    m = librosa.feature.melspectrogram(y=y, sr=SR, n_mels=128, n_fft=2048, hop_length=512)
    return ((librosa.power_to_db(m, ref=np.max) + 80) / 80).astype("float32")


def embed(waves):
    return ext.predict(np.stack([mel(w) for w in waves])[..., None], verbose=0)


st.title("Adaptive Sound Monitor")
thr = st.sidebar.slider("Unknown-sound threshold", 0.3, 0.95, 0.6, 0.05)
cur = [v["version"] for v in st.session_state.versions if v["accepted"]][-1]
st.sidebar.metric("Current model", f"v{cur}")
st.sidebar.write(f"Known sounds: {len(S['names'])}")

tab1, tab2, tab3 = st.tabs(["Detect", "Teach a new sound", "Model versions"])

with tab1:
    rec = st.audio_input("Record a sound")
    up = st.file_uploader("...or upload a .wav file", type=["wav"])
    src = rec or up
    if src:
        y = wave(src.getvalue())
        p = predict_proba(embed([y]), S["W"], S["b"])[0]
        top = np.argsort(p)[::-1][:3]
        st.image(np.flipud(mel(y)), caption="Log-mel spectrogram (model yahi dekhta hai)", clamp=True)
        if p[top[0]] < thr:
            st.warning(f"Unknown sound: model ko yakeen nahi ({p[top[0]]:.0%} < {thr:.0%}). "
                       f"Sab se qareeb: {S['names'][top[0]]}")
        else:
            st.success(f"{S['names'][top[0]]} ({p[top[0]]:.0%})")
        st.bar_chart(pd.Series({S["names"][i]: float(p[i]) for i in top}))
        c1, c2 = st.columns(2)
        if c1.button("Sahi tha"):
            st.session_state.log.append(True)
        if c2.button("Ghalat tha"):
            st.session_state.log.append(False)
    log = st.session_state.log
    st.metric("Live verified accuracy (aap ki tasdeeq se)", f"{sum(log)}/{len(log)}")

with tab2:
    st.write("Naye sound ke kam az kam 10 clips (har ek 5 second tak) record ya upload karo.")
    name = st.text_input("New sound name (jaise doorbell)").strip()
    rec2 = st.audio_input("Record a clip", key="rec2")
    if rec2 and st.button("Add this clip"):
        st.session_state.clips.append(rec2.getvalue())
    ups = st.file_uploader("Ya clips upload karo (.wav)", type=["wav"],
                           accept_multiple_files=True, key="ups")
    clips = st.session_state.clips + [u.getvalue() for u in ups]
    st.write(f"Clips ready: {len(clips)}")

    if st.button("Train new sound"):
        if not name or name in S["names"]:
            st.error("Naya aur anokha naam likho.")
        elif len(clips) < 10:
            st.error("Kam az kam 10 clips chahiye.")
        else:
            with st.spinner("Seekh raha hai..."):
                waves = [wave(c) for c in clips]
                n_val = max(2, len(waves) // 5)
                tr_w, va_w = waves[:-n_val], waves[-n_val:]
                rng = np.random.default_rng(0)
                aug = [np.roll(w, int(rng.integers(-SR, SR))) * float(rng.uniform(0.7, 1.3))
                       for w in tr_w for _ in range(6)]
                new_train, new_val = embed(tr_w + aug), embed(va_w)
                Xr = np.vstack([emb["Xtr"], S["ex"]])
                yr = np.concatenate([emb["ytr"], S["ey"]])
                r = learn_new_class(Xr, yr, S["W"], S["b"], new_train, new_val,
                                    emb["Xte"], emb["yte"])
            n_old = S["W"].shape[1]
            st.session_state.versions.append(dict(
                version=len(st.session_state.versions) + 1, time=time.strftime("%H:%M:%S"),
                new_sound=name, old_acc=round(r["old_after"], 4), new_acc=round(r["new_acc"], 4),
                accepted=r["accepted"]))
            c1, c2, c3 = st.columns(3)
            c1.metric("Purane sounds (pehle)", f"{r['old_before']:.1%}")
            c2.metric("Purane sounds (baad)", f"{r['old_after']:.1%}")
            c3.metric(f"'{name}' (naye clips par)", f"{r['new_acc']:.0%}")
            if r["accepted"]:
                S["W"], S["b"] = r["W"], r["b"]
                S["names"].append(name)
                S["ex"] = np.vstack([S["ex"], new_train])
                S["ey"] = np.concatenate([S["ey"], np.full(len(new_train), n_old)])
                st.success("Naya model apna liya gaya.")
            else:
                st.error("Naya model REJECT: purane sounds bhool raha tha ya naya sound kam seekha. "
                         "Purana model hi rakha gaya. Aur clips (alag alag andaaz ke) try karo.")
            save_state()
            st.session_state.clips = []

with tab3:
    st.dataframe(pd.DataFrame(st.session_state.versions), use_container_width=True)
    st.caption("old_acc = ESC-50 ke fold 5 par (model ne kabhi nahi dekha). "
               "Naya model sirf tab apnaya jata hai jab purani accuracy 3 point se zyada na gire.")
