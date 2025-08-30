# train2.py

# --- Fix Unicode printing issue on Windows ---
import sys
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

# --- Imports ---
import os
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from torchvision import transforms, datasets, models

# --- Automatically find dataset folders relative to script ---
script_dir = os.path.dirname(os.path.abspath(__file__))
train_dir = os.path.join(script_dir, "train")
val_dir   = os.path.join(script_dir, "val")
num_classes = 4  # cut, uncut, human, damping

# --- Check if folders exist ---
for path in [train_dir, val_dir]:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Folder not found: {path}. Make sure it exists with class subfolders: cut, uncut, human, damping")

# --- Data transformations ---
train_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(10),
    transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
    transforms.ToTensor()
])

val_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor()
])

# --- Load datasets ---
train_dataset = datasets.ImageFolder(train_dir, transform=train_transform)
val_dataset   = datasets.ImageFolder(val_dir, transform=val_transform)

train_loader = DataLoader(train_dataset, batch_size=16, shuffle=True)
val_loader   = DataLoader(val_dataset, batch_size=16, shuffle=False)

# --- Device configuration ---
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"Using device: {device}")

# --- Load model ---
model = models.resnet18(pretrained=True)

# Freeze all layers initially
for param in model.parameters():
    param.requires_grad = False
print("🔒 All layers frozen initially.")

# Replace final layer
model.fc = nn.Linear(model.fc.in_features, num_classes)

# Unfreeze final layer
for param in model.fc.parameters():
    param.requires_grad = True
print("\n\U0001f513 Unfroze final layer for fine-tuning!\n")

model = model.to(device)

# --- Loss and optimizer ---
criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(filter(lambda p: p.requires_grad, model.parameters()), lr=1e-4)

# --- Training function ---
def train_model(num_epochs=10, unfreeze_all_after=5):
    best_val_acc = 0.0
    for epoch in range(num_epochs):
        print(f"Epoch {epoch+1}/{num_epochs}")
        model.train()
        running_loss = 0.0
        running_corrects = 0

        # --- Fine-tune all layers after certain epochs ---
        if epoch == unfreeze_all_after:
            for param in model.parameters():
                param.requires_grad = True
            optimizer = optim.Adam(model.parameters(), lr=1e-5)
            print("🔓 Unfroze all layers for full fine-tuning!\n")

        # --- Training loop ---
        for inputs, labels in train_loader:
            inputs = inputs.to(device)
            labels = labels.to(device)

            optimizer.zero_grad()
            outputs = model(inputs)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()

            running_loss += loss.item() * inputs.size(0)
            _, preds = torch.max(outputs, 1)
            running_corrects += torch.sum(preds == labels.data)

        epoch_loss = running_loss / len(train_dataset)
        epoch_acc = running_corrects.double() / len(train_dataset)
        print(f"Train Loss: {epoch_loss:.4f}, Train Acc: {epoch_acc:.4f}")

        # --- Validation loop ---
        model.eval()
        val_loss = 0.0
        val_corrects = 0
        with torch.no_grad():
            for inputs, labels in val_loader:
                inputs = inputs.to(device)
                labels = labels.to(device)
                outputs = model(inputs)
                loss = criterion(outputs, labels)
                val_loss += loss.item() * inputs.size(0)
                _, preds = torch.max(outputs, 1)
                val_corrects += torch.sum(preds == labels.data)

        val_epoch_loss = val_loss / len(val_dataset)
        val_epoch_acc = val_corrects.double() / len(val_dataset)
        print(f"Val Loss: {val_epoch_loss:.4f}, Val Acc: {val_epoch_acc:.4f}\n")

        # --- Save best model ---
        if val_epoch_acc > best_val_acc:
            best_val_acc = val_epoch_acc
            torch.save(model.state_dict(), os.path.join(script_dir, "best_model.pth"))
            print("💾 Best model saved!\n")

    print("\n\U0001f389 Training completed!\n")  # 🎉 emoji
    print(f"Best validation accuracy: {best_val_acc:.4f}")

# --- Main ---
if __name__ == "__main__":
    train_model(num_epochs=10, unfreeze_all_after=5)
