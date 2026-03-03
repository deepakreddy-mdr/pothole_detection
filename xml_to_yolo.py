import os
import xml.etree.ElementTree as ET

# Class names (only pothole)
classes = ["pothole"]

xml_dir = "dataset/annotations_xml/train"
img_dir = "dataset/images/train"
label_dir = "dataset/labels/train"

os.makedirs(label_dir, exist_ok=True)

for xml_file in os.listdir(xml_dir):
    if not xml_file.endswith(".xml"):
        continue

    tree = ET.parse(os.path.join(xml_dir, xml_file))
    root = tree.getroot()

    filename = root.find("filename").text
    img_path = os.path.join(img_dir, filename)

    if not os.path.exists(img_path):
        continue

    size = root.find("size")
    img_w = int(size.find("width").text)
    img_h = int(size.find("height").text)

    txt_name = xml_file.replace(".xml", ".txt")
    txt_path = os.path.join(label_dir, txt_name)

    with open(txt_path, "w") as f:
        for obj in root.findall("object"):
            cls = obj.find("name").text
            if cls not in classes:
                continue

            cls_id = classes.index(cls)
            box = obj.find("bndbox")

            xmin = int(box.find("xmin").text)
            ymin = int(box.find("ymin").text)
            xmax = int(box.find("xmax").text)
            ymax = int(box.find("ymax").text)

            x_center = ((xmin + xmax) / 2) / img_w
            y_center = ((ymin + ymax) / 2) / img_h
            w = (xmax - xmin) / img_w
            h = (ymax - ymin) / img_h

            f.write(f"{cls_id} {x_center} {y_center} {w} {h}\n")

print(" XML to YOLO conversion completed")
