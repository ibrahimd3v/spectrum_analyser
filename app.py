"""Browser version. Run with: streamlit run app.py"""

import matplotlib.pyplot as plt
import streamlit as st

from analyser.loading import loadWav
from analyser.pipeline import analyse
from analyser.plotting import makeFigure

st.title("Audio spectrum analyser")
st.write("Upload a WAV file of a single melody line to see its spectrum and notes.")

# Streamlit reruns this whole script every time a file is uploaded
upload = st.file_uploader("WAV file", type="wav")
if upload is None:
    st.stop()

st.audio(upload)
try:
    samples, sampleRate = loadWav(upload)
    result = analyse(samples, sampleRate)
except ValueError as error:
    st.error(f"Could not analyse this file: {error}")
    st.stop()

figure = makeFigure(result, title=upload.name)
st.pyplot(figure)
plt.close(figure)          # frees the memory, since the app keeps running

st.subheader("Notes")
if len(result["notes"]) == 0:
    st.write("No clear notes found.")
else:
    st.dataframe(result["notes"])
