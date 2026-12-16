import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

MODEL_NAME = "facebook/nllb-200-distilled-600M"

tokenizer = None
model = None


def translate_to_english(text, language):
    global tokenizer, model

    if not text:
        return None

    if language == "en-IN":
        return text

    languages = {
        "kn-IN": "kan_Knda",
        "hi-IN": "hin_Deva"
    }

    source = languages.get(language)

    if source is None:
        print("Unsupported language.")
        return None

    try:
        if model is None:
            print("Loading translation model...")

            tokenizer = AutoTokenizer.from_pretrained(
                MODEL_NAME
            )

            model = AutoModelForSeq2SeqLM.from_pretrained(
                MODEL_NAME
            )

            model.eval()

        tokenizer.src_lang = source

        inputs = tokenizer(
            text,
            return_tensors="pt"
        )

        with torch.inference_mode():
            output = model.generate(
                **inputs,
                forced_bos_token_id=tokenizer.convert_tokens_to_ids(
                    "eng_Latn"
                ),
                max_new_tokens=256
            )

        return tokenizer.decode(
            output[0],
            skip_special_tokens=True
        )

    except Exception as e:
        print("Translation error:", e)
        return None


if __name__ == "__main__":

    text = "ನನ್ನ ಹೆಸರು ರವಿ. ನನಗೆ 25 ವರ್ಷ. ನನಗೆ ಮೂರು ದಿನಗಳಿಂದ ಜ್ವರ ಮತ್ತು ತಲೆನೋವು ಇದೆ."

    print("Original Text:")
    print(text)

    result = translate_to_english(text, "kn-IN")

    print("\nEnglish Translation:")
    print(result)