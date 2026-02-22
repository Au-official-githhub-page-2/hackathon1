import streamlit.components.v1 as components

def enable_tab_voice_navigation():
    components.html("""
    <script>
    function speak(text){
        const utter = new SpeechSynthesisUtterance(text);
        speechSynthesis.cancel();
        speechSynthesis.speak(utter);
    }

    document.addEventListener("focusin", function(e){
        let label = e.target.innerText || 
                    e.target.placeholder || 
                    e.target.getAttribute("aria-label");

        if(label){
            speak(label);
        }
    });
    </script>
    """, height=0)

def enable_focus_highlight():
    components.html("""
    <style>
    button:focus {
        outline: 4px solid red !important;
    }
    input:focus {
        outline: 4px solid blue !important;
    }
    textarea:focus {
        outline: 4px solid green !important;
    }
    </style>
    """, height=0)