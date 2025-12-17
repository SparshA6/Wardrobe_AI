from ultralytics import YOLO
import cv2
import os

# --- SWITCH TO STANDARD MODEL (No CLIP required) ---
# 'yolov8n.pt' will download automatically and works on ALL Python versions.
print("🧠 Loading Standard YOLO Model...")
model = YOLO('yolov8n.pt') 

def analyze_wardrobe_folder(folder_path):
    print(f"📂 Scanning folder: {folder_path}...")
    
    # Walk through your data folder
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            if file.lower().endswith(('.png', '.jpg', '.jpeg')):
                img_path = os.path.join(root, file)
                
                # Run detection with lower confidence threshold
                results = model.predict(img_path, conf=0.25)
                
                img = cv2.imread(img_path)
                found_something = False
                
                for r in results:
                    for box, cls_id in zip(r.boxes.xyxy, r.boxes.cls):
                        class_name = model.names[int(cls_id)]
                        
                        # FILTER: Only show fashion-related items
                        # YOLO Standard classes include 80 items (cars, dogs, etc.)
                        # We filter for: person, backpack, umbrella, handbag, tie, suitcase
                        fashion_items = ['person', 'backpack', 'umbrella', 'handbag', 'tie', 'suitcase']
                        
                        if class_name in fashion_items:
                            found_something = True
                            x1, y1, x2, y2 = map(int, box)
                            # Draw Green Box
                            cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
                            # Add Label
                            cv2.putText(img, class_name, (x1, y1 - 10), 
                                      cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
                            print(f"✅ Found: {class_name} in {file}")

                if found_something:
                    cv2.imshow("Standard YOLO Scanner", img)
                    # Wait for key press to move to next image (press 'q' to quit)
                    if cv2.waitKey(0) == ord('q'):
                        return
                else:
                    print(f"⚠️ No fashion items found in {file}")

    cv2.destroyAllWindows()

if __name__ == "__main__":
    # Ensure this folder exists. If not, create it or change the name.
    if not os.path.exists("wardrobe_dataset"):
        os.makedirs("wardrobe_dataset")
        print("⚠️ 'wardrobe_dataset' folder created. Please put images inside it!")
    
    analyze_wardrobe_folder("wardrobe_dataset")