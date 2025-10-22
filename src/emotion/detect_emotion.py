from transformers import pipeline

class EmotionDetector:
    """
    Detects the dominant emotion in a piece of text using a pretrained
    Hugging Face model.
    """
    def __init__(self, model_name: str = "cardiffnlp/twitter-roberta-base-emotion"):
        """
        Initializes the emotion detection pipeline.
        The model is downloaded from Hugging Face Hub on first use.
        """
        try:
            # Using device=-1 forces CPU, change to 0 for GPU if available and configured
            print("Initializing emotion detection pipeline...")
            self.classifier = pipeline(
                "text-classification",
                model=model_name,
                return_all_scores=False,
                device=-1  # Use CPU
            )
            print("Emotion detection pipeline loaded successfully.")
        except Exception as e:
            print(f"Error initializing emotion detection pipeline: {e}")
            self.classifier = None

    def detect_emotion(self, text: str) -> str:
        """
        Analyzes the text and returns the label of the most likely emotion.

        Args:
            text (str): The input text to analyze.

        Returns:
            str: The detected emotion label (e.g., 'joy', 'anger').
                 Returns 'neutral' if the classifier fails.
        """
        if not self.classifier:
            print("Emotion classifier not available.")
            return "neutral"
            
        try:
            # The pipeline returns a list of dictionaries, e.g., [{'label': 'joy', 'score': 0.9...}]
            results = self.classifier(text)
            # We only want the label of the top result
            return results[0]['label']
        except Exception as e:
            print(f"Error during emotion detection: {e}")
            return "neutral"

# Example usage for testing the module directly
if __name__ == '__main__':
    detector = EmotionDetector()
    
    test_text_1 = "I am so happy to see you!"
    emotion_1 = detector.detect_emotion(test_text_1)
    print(f"Text: '{test_text_1}' -> Detected Emotion: {emotion_1}")

    test_text_2 = "This is incredibly frustrating, it's not working at all."
    emotion_2 = detector.detect_emotion(test_text_2)
    print(f"Text: '{test_text_2}' -> Detected Emotion: {emotion_2}")

    test_text_3 = "The weather is calm today."
    emotion_3 = detector.detect_emotion(test_text_3)
    print(f"Text: '{test_text_3}' -> Detected Emotion: {emotion_3}")

