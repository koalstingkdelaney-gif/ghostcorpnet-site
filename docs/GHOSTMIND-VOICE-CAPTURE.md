# GHOSTMIND browser voice capture

The owner Action Center supports browser speech recognition when the browser exposes the Web Speech API (SpeechRecognition or webkitSpeechRecognition).

## Privacy and control

- The microphone is requested only after the owner presses **Start voice capture**.
- The owner presses **Stop recording** to end the session. Navigation away also requests a stop.
- Recognized text is placed into the editable transcript field. The user can correct it before saving.
- Capturing a transcript does not store it. The separate Save action still requires the explicit private-memory consent checkbox.
- No raw audio is uploaded by this feature. Browser speech-recognition providers may process audio according to browser/platform behavior; this page does not control that provider's retention or processing.
- No background or always-on microphone capture is implemented.

## Compatibility

Web Speech API support varies by browser, operating system, permissions and network conditions. Unsupported browsers retain manual transcript entry. Quest/mobile compatibility must be verified on the target browser before it is advertised as supported.

## Scope

This feature transcribes spoken input into a user-reviewed text transcript. It does not decode neural signals, read unspoken thoughts, or dispatch ideas automatically.
