import tensorflow as tf
from pathlib import Path
data = Path('dataset')
if not data.is_dir():
    raise SystemExit('Create dataset folder with one subfolder per class first.')
train = tf.keras.utils.image_dataset_from_directory(data, validation_split=0.2, subset='training', seed=123, image_size=(224,224), batch_size=16)
val = tf.keras.utils.image_dataset_from_directory(data, validation_split=0.2, subset='validation', seed=123, image_size=(224,224), batch_size=16)
names = train.class_names
if len(names)<2:
    raise SystemExit('At least two class folders are required.')
model = tf.keras.Sequential([
    tf.keras.layers.Input(shape=(224,224,3)),
    tf.keras.layers.Rescaling(1./255),
    tf.keras.layers.Conv2D(32,3,activation='relu'),
    tf.keras.layers.MaxPooling2D(),
    tf.keras.layers.Conv2D(64,3,activation='relu'),
    tf.keras.layers.MaxPooling2D(),
    tf.keras.layers.Conv2D(128,3,activation='relu'),
    tf.keras.layers.GlobalAveragePooling2D(),
    tf.keras.layers.Dense(len(names),activation='softmax')
])
model.compile(optimizer='adam',loss='sparse_categorical_crossentropy',metrics=['accuracy'])
model.fit(train,validation_data=val,epochs=20)
model.save('crop_model.keras')
Path('labels.txt').write_text('\n'.join(names), encoding='utf-8')
