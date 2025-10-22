import os
import google.generativeai as genai

print("--- Starting Gemini Model Compatibility Test ---")

# Step 1: Get the API Key
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    print("\nERROR: GOOGLE_API_KEY environment variable not set.")
    print("Please run 'set GOOGLE_API_KEY=your_key_here' before running this script.")
else:
    print("API Key found. Configuring Gemini...")
    
    try:
        # Step 2: Configure the library
        genai.configure(api_key=api_key)
        
        print("\nSuccessfully connected. Asking Google for available models...")
        
        # Step 3: List all available models
        model_list = []
        for m in genai.list_models():
            # We only care about models that support the 'generateContent' method
            if 'generateContent' in m.supported_generation_methods:
                model_list.append(m.name)

        if not model_list:
             print("\n❌ FAILURE: Could not find any models that support text generation for your API key.")
             print("This could be a permissions or billing issue with your Google Cloud project.")
        else:
            print("\n✅ SUCCESS! Found compatible models.")
            print("-" * 20)
            print("You MUST use one of the following model names in the code:")
            for name in model_list:
                print(f"  - {name}")
            print("-" * 20)
            print("\nNext Step: Copy the best model name (e.g., 'models/gemini-1.5-flash-latest') and paste it into 'src/generation/generate_reply.py'.")

    except Exception as e:
        print("\n❌ FAILURE: The API call failed.")
        print("-" * 20)
        print("Here is the exact error message from Google:")
        print(e)
        print("-" * 20)

print("\n--- Test Complete ---")

