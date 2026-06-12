
import tkinter as tk 
import ollama 
code = input("Enter the code :  ")
response = ollama.chat(
    model="llama3",
    messages=[
        {
            "role": "user",
            "content" : "explain this this code : " + code 
        },
    ],
)

print(response["message"]["content"]) 


import threading
import tkinter as tk
from tkinter import scrolledtext
import ollama


class LocalAIApp:

    def __init__(self, root):
        self.root = root
        self.root.title("My Local AI Assistant")
        self.root.geometry("600x500")

        # 1. Create the Chat Display Area (Scrollable Text)
        self.chat_display = scrolledtext.ScrolledText(
            root, wrap=tk.WORD, state="disabled", font=("Arial", 12)
        )
        self.chat_display.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        # 2. Create the Input Field Box at the bottom
        self.input_field = tk.Entry(root, font=("Arial", 13))
        self.input_field.pack(
            padx=10, pady=(0, 5), fill=tk.X, side=tk.LEFT, expand=True
        )
        self.input_field.bind(
            "<Return>", self.send_message_thread
        )  # Press Enter to send

        # 3. Create the Send Button
        self.send_button = tk.Button(
            root, text="Send", command=self.send_message_thread, font=("Arial", 11)
        )
        self.send_button.pack(padx=(0, 10), pady=(0, 5), side=tk.RIGHT)

        # Maintain chat history for context
        self.messages = []

    def append_to_chat(self, sender, text):
        """Helper function to insert text safely into the disabled text box."""
        self.chat_display.config(state="normal")
        self.chat_display.insert(tk.END, f"{sender}: {text}\n")
        self.chat_display.see(tk.END)  # Auto-scroll to the bottom
        self.chat_display.config(state="disabled")

    def send_message_thread(self, event=None):
        """Starts a background thread to call Ollama so the UI doesn't freeze."""
        user_text = self.input_field.get().strip()
        if not user_text:
            return

        # Clear input field and show user prompt
        self.input_field.delete(0, tk.END)
        self.append_to_chat("You", user_text)

        # Save to conversation history
        self.messages.append({"role": "user", "content": user_text})

        # Disable input/button while thinking
        self.input_field.config(state="disabled")
        self.send_button.config(state="disabled")

        # Spin up a separate thread for Ollama API streaming
        threading.Thread(target=self.get_ollama_response, daemon=True).start()

    def get_ollama_response(self):
        """Queries Ollama and streams the chunks directly into the UI."""
        try:
            # Set up the stream
            stream = ollama.chat(
                model="llama3", messages=self.messages, stream=True
            )

            # Insert the AI label header
            self.chat_display.config(state="normal")
            self.chat_display.insert(tk.END, "AI: ")
            self.chat_display.config(state="disabled")

            full_response = ""

            # Read chunks live and inject them directly into Tkinter text box
            for chunk in stream:
                content = chunk["message"]["content"]
                full_response += content

                self.chat_display.config(state="normal")
                self.chat_display.insert(tk.END, content)
                self.chat_display.see(tk.END)
                self.chat_display.config(state="disabled")

            # Add a newline spacer at the end of the response
            self.chat_display.config(state="normal")
            self.chat_display.insert(tk.END, "\n\n")
            self.chat_display.config(state="disabled")

            # Save full AI response to message history
            self.messages.append({"role": "assistant", "content": full_response})

        except Exception as e:
            self.append_to_chat("System Error", str(e))

        finally:
            # Re-enable input fields once generation finishes
            self.input_field.config(state="normal")
            self.send_button.config(state="normal")
            self.input_field.focus()


# Initialize and launch the window
if __name__ == "__main__":
    root = tk.Tk()
    app = LocalAIApp(root)
    root.mainloop()