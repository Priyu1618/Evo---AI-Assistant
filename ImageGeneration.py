# ImageGeneration.py

import asyncio
import os
from random import randint
from PIL import Image
import requests
from dotenv import get_key
import sys
from time import sleep

def open_images(prompt):
    folder_path = r"Data" #Folder where the images are stored
    prompt = prompt.replace("","_") #Replace spaces in prompt with underscores
    
    Files = [f"{prompt}{i}.jpg" for i in range(1, 5)]

    for jpg_file in Files:
        image_path = os.path.join(folder_path, jpg_file)
    
        try:
            #Try to open and display the image
            img = Image.open(image_path)
            print(f"Opening image: {image_path}")
            img.show()
            sleep(1) #Pause for 1 second before showing the next image
        except IOError:

            print(f"Unable to open {image_path}")

# API configuration for Hugging Face
API_URL = "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-xl-base-1.0"
headers = {"Authorization": f"Bearer {get_key('HuggingFaceApiKey')}"}

async def query(payload):
    response = await asyncio.to_thread(requests.post, API_URL, headers=headers, json=payload)
    return response.content


async def generate_images(prompt: str):
    """Generate image based on the given prompt"""
    tasks = []
    
    # Create image generation tasks
    for i in range(4):  # Generate 4 images
        payload = {
            "inputs": f"{prompt}, quality=excellent, sharpness=maximum, ultra high details, high resolution, seed={randint(0, 1000000)}"
        }
        task = asyncio.create_task(query(payload))
        tasks.append(task)
    
    # Wait for all tasks to complete
    image_bytes_list = await asyncio.gather(*tasks)

    #Save the generated images to files
    for i, image_bytes in enumerate(image_bytes_list):
        with open(f'Data/{prompt.replace(" ", "")}{i+1}.jpg', 'wb') as f:
            f.write(image_bytes)
            
def GenerateImages(prompt: str):
    asyncio.run(generate_images(prompt)) 
    open_images(prompt) 
#Main loop to monitor for image generation requests
while True:
    try: 
        #Read the status and prompt from the data file
        with open(r"Frontend\Files\ImageGeneration.data", "r") as f:
            Data: str = f.read()
        Prompt, Status = Data.split(",")
# If the status indicates an image generation request
        if Status=="True":
            print("Generating Images...")
            ImageStatus = GenerateImages(prompt = Prompt)

            with open("Frontend\Files\ImageGeneration.data", "w") as f:
                f.write("False, False")
                break
        else:
            sleep(1) 
    except:
        pass
