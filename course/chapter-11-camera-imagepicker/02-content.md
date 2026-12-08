# บทที่ 11 การใช้งานกล้อง อัลบั้มภาพ และระบบจัดเก็บไฟล์เนทีฟร่วมกับคลาวด์

การพัฒนาแอปพลิเคชันมือถือที่รองรับการจัดการรูปภาพไม่ได้จำกัดอยู่เพียงการถ่ายภาพหรือดึงภาพขึ้นมาแสดงผลบนหน้าจอเท่านั้น แต่ผู้พัฒนาจำเป็นต้องเข้าใจกลไกการขอสิทธิ์ความมั่นคงปลอดภัยและการบริหารพื้นที่จัดเก็บไฟล์ในแต่ละระดับอย่างเหมาะสม บทเรียนนี้มุ่งเน้นการศึกษาการใช้งานกล้องพรีวิวสดและอัลบั้มภาพเนทีฟใน Expo SDK 54 ควบคู่กับการจัดการระบบไฟล์ทั้งสามรูปแบบหลัก ได้แก่ พื้นที่จัดเก็บเฉพาะแอปพลิเคชัน คลังสื่อสาธารณะร่วมกับแอปพลิเคชันอื่นในอุปกรณ์ และระบบจัดเก็บไฟล์บนเครือข่ายคลาวด์ผ่านบริการ Supabase Storage

---

## 11.1 กลไกการจัดการสิทธิ์กล้องถ่ายรูปและคลังภาพ

การเข้าถึงฮาร์ดแวร์กล้องถ่ายรูปและการสืบค้นรูปภาพส่วนตัวภายในเครื่องถือเป็นประเด็นละเอียดอ่อนด้านความเป็นส่วนตัวของผู้ใช้งาน ระบบปฏิบัติการ iOS และ Android จึงกำหนดมาตรการความปลอดภัยโดยบังคับให้แอปพลิเคชันต้องยื่นขออนุญาตสิทธิ์แยกตามประเภทการใช้งานอย่างชัดเจน (Expo, 2024)

### 1) สิทธิ์การเปิดเลนส์กล้อง (Camera Permission)

สำหรับการเปิดรับสัญญาณภาพสดเพื่อถ่ายรูปภายในแอปพลิเคชัน ผู้พัฒนาสามารถเรียกใช้ Hook ชื่อ `useCameraPermissions()` จากแพ็คเกจ `expo-camera` เพื่อตรวจสอบสถานะปัจจุบันและส่งคำขออนุญาตใช้งานกล้องไปยังระบบปฏิบัติการได้โดยตรง

```tsx
import { useCameraPermissions } from 'expo-camera';

const [permission, requestPermission] = useCameraPermissions();

// ตรวจสอบสถานะการได้รับสิทธิ์
if (!permission) {
  // สถานะยังคงกำลังโหลดเช็ค
}
if (!permission.granted) {
  // สิทธิ์ยังไม่ได้เปิดอนุมัติ ต้องกดเรียก requestPermission()
}
```

### 2) สิทธิ์การเข้าถึงคลังสื่อเพื่อเลือกรูปภาพ (Media Library Permission)

สำหรับการดึงภาพถ่ายที่มีอยู่เดิมในคลังอัลบั้มของอุปกรณ์มาใช้งานผ่านไลบรารี `expo-image-picker` ผู้พัฒนาจำเป็นต้องร้องขอสิทธิ์การเข้าถึงคลังสื่อแยกต่างหากจากสิทธิ์ของกล้องถ่ายรูปดังตัวอย่างต่อไปนี้

```tsx
import * as ImagePicker from 'expo-image-picker';

const requestGalleryPermission = async () => {
  const { status } = await ImagePicker.requestMediaLibraryPermissionsAsync();
  if (status !== 'granted') {
    alert('จำเป็นต้องขอสิทธิ์เข้าถึงคลังภาพเพื่อเลือกรูปอวาตาร์');
  }
};
```

---

## 11.2 การใช้งาน CameraView เพื่อพรีวิวภาพสดและสลับมุมกล้อง

ในสภาพแวดล้อมของ Expo SDK 54 คอมโพเนนต์มาตรฐานที่ใช้สำหรับแสดงภาพเคลื่อนไหวสดจากเลนส์กล้องคือ `CameraView` ซึ่งได้รับการออกแบบขึ้นมาทดแทนคอมโพเนนต์ `Camera` รุ่นเดิมเพื่อให้มีโครงสร้างการควบคุมที่ทันสมัยและเสถียรยิ่งขึ้น (Expo, 2024)

### พร็อพส์หลักที่ใช้ควบคุม CameraView

การทำงานของคอมโพเนนต์ `CameraView` อาศัยพร็อพส์สำคัญหลายประการในการกำหนดพฤติกรรมของเลนส์กล้อง ได้แก่ พร็อพส์ `facing` สำหรับระบุทิศทางของเลนส์ที่ต้องการเปิดใช้งานโดยรับค่าเป็น `'front'` สำหรับกล้องหน้าหรือ `'back'` สำหรับกล้องหลัง พร็อพส์ `autofocus` สำหรับควบคุมระบบปรับระยะโฟกัสภาพอัตโนมัติด้วยค่า `'on'` หรือ `'off'` และพร็อพส์ `ref` สำหรับผูกตัวแปรอ้างอิงเข้ากับอินสแตนซ์ของกล้องเพื่อใช้เรียกคำสั่งลั่นชัตเตอร์บันทึกภาพนิ่งในลำดับถัดไป

```tsx
import React, { useState } from 'react';
import { StyleSheet, Text, View, Button, TouchableOpacity } from 'react-native';
import { CameraView, CameraType, useCameraPermissions } from 'expo-camera';

export default function CameraPreviewApp() {
  const [facing, setFacing] = useState<CameraType>('front');
  const [permission, requestPermission] = useCameraPermissions();

  if (!permission) return <View />; // กำลังโหลดเช็คสิทธิ์

  if (!permission.granted) {
    return (
      <View style={styles.container}>
        <Text style={styles.text}>แอปต้องการสิทธิ์เข้าใช้กล้องถ่ายรูป</Text>
        <Button onPress={requestPermission} title="อนุมัติสิทธิ์การเข้าใช้งานกล้อง" />
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <CameraView style={styles.camera} facing={facing}>
        <View style={styles.buttonContainer}>
          <TouchableOpacity 
            style={styles.button} 
            onPress={() => setFacing(curr => curr === 'back' ? 'front' : 'back')}
          >
            <Text style={styles.buttonText}>🔄 สลับมุมกล้อง</Text>
          </TouchableOpacity>
        </View>
      </CameraView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, justifyContent: 'center' },
  camera: { flex: 1 },
  buttonContainer: { flex: 1, justifyContent: 'flex-end', margin: 40 },
  button: { backgroundColor: 'rgba(0,0,0,0.5)', padding: 12, borderRadius: 8, alignItems: 'center' },
  buttonText: { color: 'white', fontWeight: 'bold' },
  text: { textAlign: 'center', marginBottom: 10 }
});
```

---

## 11.3 การลั่นชัตเตอร์ถ่ายภาพนิ่งด้วยเมธอด takePictureAsync

การบันทึกภาพจากหน้าจอพรีวิวสดออกมาเป็นไฟล์ภาพนิ่งดำเนินการโดยผูกตัวแปรอ้างอิงด้วย Hook `useRef` เข้ากับคอมโพเนนต์ `CameraView` จากนั้นจึงเรียกใช้เมธอดอะซิงโครนัส `takePictureAsync()` เพื่อประมวลผลและรับค่าที่อยู่ไฟล์ชั่วคราวกลับมาใช้งาน (Expo, 2024)

```tsx
import React, { useRef } from 'react';
import { CameraView } from 'expo-camera';
import { TouchableOpacity, Text } from 'react-native';

export default function CaptureComponent() {
  const cameraRef = useRef<CameraView | null>(null);

  const takePhoto = async () => {
    if (cameraRef.current) {
      const result = await cameraRef.current.takePictureAsync({
        quality: 0.8,         // คุณภาพการบีบอัดภาพ (0.0 ถึง 1.0)
        skipProcessing: false // จัดการหมุนทิศทางภาพถ่ายให้อัตโนมัติ
      });
      // ผลลัพธ์จะคืนค่าเป็นอ็อบเจกต์ที่มี URI ไฟล์ภาพชั่วคราวชี้ที่หน่วยความจำแคช
      console.log('ที่อยู่รูปถ่ายชั่วคราว:', result?.uri);
    }
  };

  return (
    <CameraView ref={cameraRef} style={{ flex: 1 }}>
      <TouchableOpacity onPress={takePhoto} style={{ alignSelf: 'center', margin: 40 }}>
        <Text style={{ color: 'white', fontSize: 18, fontWeight: 'bold' }}>📸 ลั่นชัตเตอร์</Text>
      </TouchableOpacity>
    </CameraView>
  );
}
```

---

## 11.4 การเลือกรูปภาพและสื่อผ่านไลบรารี expo-image-picker

ในกรณีที่ต้องการให้ผู้ใช้งานเลือกรูปภาพที่มีอยู่แล้วในอัลบั้มของอุปกรณ์ขึ้นมาแสดงผลหรือแก้ไขสัดส่วน ผู้พัฒนาสามารถใช้ไลบรารี `expo-image-picker` ผ่านการเรียกคำสั่งอะซิงโครนัส `launchImageLibraryAsync()` เพื่อเปิดหน้าต่างเลือกไฟล์สื่อระดับเนทีฟของระบบปฏิบัติการ (Expo, 2024)

```tsx
import React, { useState } from 'react';
import { View, Button, Image, StyleSheet } from 'react-native';
import * as ImagePicker from 'expo-image-picker';

export default function PickImageApp() {
  const [imageUri, setImageUri] = useState<string | null>(null);

  const pickImage = async () => {
    const result = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: ImagePicker.MediaTypeOptions.Images, // คัดเฉพาะประเภทไฟล์ภาพนิ่ง
      allowsEditing: true, // เปิดกรอบแก้ไข/ตัดรูปภาพหน้าเนทีฟของอุปกรณ์
      aspect: [1, 1],      // บังคับครอปเป็นสัดส่วนจัตุรัส กว้าง:สูง
      quality: 0.8,        // กำหนดความละเอียดผลลัพธ์
    });

    if (!result.canceled && result.assets && result.assets.length > 0) {
      setImageUri(result.assets[0].uri);
    }
  };

  return (
    <View style={styles.container}>
      <Button title="เลือกรูปภาพจากอัลบั้ม" onPress={pickImage} />
      {imageUri && <Image source={{ uri: imageUri }} style={styles.image} />}
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, justifyContent: 'center', alignItems: 'center' },
  image: { width: 150, height: 150, borderRadius: 75, marginTop: 15 }
});
```

---

## 11.5 ระบบจัดการไฟล์แบบ Private Sandbox Storage ด้วย expo-file-system

ไฟล์รูปภาพที่ได้จากการถ่ายภาพด้วยกล้องหรือจากการเลือกผ่าน Image Picker จะถูกสร้างและจัดเก็บไว้ในพื้นที่หน่วยความจำชั่วคราวหรือ Cache Directory ของแอปพลิเคชันเสมอ (Expo, 2024) โดยระบบปฏิบัติการ iOS และ Android จะจำกัดขอบเขตพื้นที่จัดเก็บภายในแอปพลิเคชันไว้ในบริเวณปลอดภัยที่เรียกว่า Sandbox ซึ่งจำแนกออกเป็น 2 พื้นที่หลักดังต่อไปนี้

1) โฟลเดอร์แคช (`cacheDirectory`) ทำหน้าที่จัดเก็บไฟล์ผลลัพธ์ชั่วคราวซึ่งมีข้อจำกัดสำคัญคือระบบปฏิบัติการสามารถกวาดล้างไฟล์ในพื้นที่นี้ออกโดยอัตโนมัติเมื่อพื้นที่จัดเก็บของอุปกรณ์เหลือน้อย ส่งผลให้รูปโปรไฟล์ที่อ้างอิงพาธแคชเดิมอาจสูญหายเมื่อเปิดใช้งานแอปพลิเคชันในภายหลัง
2) โฟลเดอร์เอกสาร (`documentDirectory`) ทำหน้าที่จัดเก็บไฟล์ข้อมูลสำคัญเฉพาะตัวของแอปพลิเคชันอย่างถาวร โดยระบบปฏิบัติการจะไม่เข้ามาลบไฟล์ในโฟลเดอร์นี้จนกว่าผู้ใช้งานจะดำเนินการถอนการติดตั้งแอปพลิเคชันออกจากอุปกรณ์ด้วยตนเอง

ดังนั้น หากต้องการเก็บรักษารูปโปรไฟล์แบบออฟไลน์ให้คงทนถาวรภายในแอปพลิเคชัน ผู้พัฒนาจำเป็นต้องคัดลอกไฟล์ออกจากโฟลเดอร์แคชไปยังโฟลเดอร์เอกสารด้วยไลบรารี `expo-file-system` ตามตัวอย่างโค้ดต่อไปนี้

```tsx
import * as FileSystem from 'expo-file-system';

const copyToPrivateStorage = async (temporaryUri: string): Promise<string | null> => {
  try {
    const filename = `profile_avatar_${Date.now()}.jpg`; // ตั้งชื่อใหม่ไม่ให้ชนกัน
    const destinationUri = `${FileSystem.documentDirectory}${filename}`;

    // ย้ายไฟล์จาก Cache ไปยังโฟลเดอร์ Document ส่วนตัวของแอป
    await FileSystem.copyAsync({
      from: temporaryUri,
      to: destinationUri,
    });

    console.log('ไฟล์ถูกเก็บไว้แบบถาวรเฉพาะตัวแอปที่:', destinationUri);
    return destinationUri; // คืนค่าที่อยู่ใหม่เพื่อนำไปเซฟลง AsyncStorage ต่อไป
  } catch (error) {
    console.error('คัดลอกไฟล์ Sandbox ล้มเหลว:', error);
    return null;
  }
};
```

---

## 11.6 ระบบจัดการไฟล์แบบ Shared Media Storage ด้วย expo-media-library

ในกรณีที่แอปพลิเคชันต้องการบันทึกภาพถ่ายส่งออกไปยังคลังรูปภาพหลักของโทรศัพท์มือถือเพื่อให้แอปพลิเคชันภายนอก เช่น แอปพลิเคชันสื่อสังคมออนไลน์หรือแอปพลิเคชันสนทนา สามารถมองเห็นและนำรูปภาพนั้นไปใช้งานต่อได้ ผู้พัฒนาจะต้องเปลี่ยนจากการบันทึกใน Sandbox มาเป็นการลงทะเบียนไฟล์เข้าสู่คลังสื่อสาธารณะของเครื่องด้วยไลบรารี `expo-media-library` (Expo, 2024)

### การติดตั้งไลบรารีคลังสื่อสาธารณะ

```bash
npx expo install expo-media-library
```

### การกำหนดปลั๊กอินขอสิทธิ์ในไฟล์ `app.json`

```json
{
  "expo": {
    "plugins": [
      [
        "expo-media-library",
        {
          "photosPermission": "แอปต้องการขอสิทธิ์เข้าถึงเพื่อบันทึกไฟล์ภาพถ่ายลงสู่แกลเลอรีของคุณ"
        }
      ]
    ]
  }
}
```

### ตัวอย่างการบันทึกไฟล์รูปภาพเข้าสู่คลังภาพสาธารณะ

เมื่อสั่งทำงานเมธอด `createAssetAsync` ระบบจะคัดลอกและสร้างรายการสื่อใหม่ลงในคลังภาพส่วนกลางของอุปกรณ์ทันที ทำให้แอปพลิเคชันอื่นที่ได้รับสิทธิ์เข้าถึงคลังภาพสามารถตรวจพบรูปภาพดังกล่าวได้โดยสมบูรณ์

```tsx
import * as MediaLibrary from 'expo-media-library';
import { Alert } from 'react-native';

const saveToSharedGallery = async (localUri: string) => {
  try {
    // 1. ตรวจสอบสิทธิ์เข้าถึงคลังสื่อในเครื่องก่อนเขียนข้อมูล
    const { status } = await MediaLibrary.requestPermissionsAsync();
    if (status !== 'granted') {
      Alert.alert('สิทธิ์ถูกปฏิเสธ', 'กรุณาอนุมัติสิทธิ์เข้าถึงแกลเลอรีสาธารณะ');
      return;
    }

    // 2. สร้างสินทรัพย์ภาพ (Asset) บันทึกลงเครื่องภายนอกแซนด์บ็อกซ์
    const asset = await MediaLibrary.createAssetAsync(localUri);
    Alert.alert('บันทึกสำเร็จ!', 'รูปภาพของท่านถูกจัดเก็บลงแกลเลอรีส่วนกลางแล้ว');
    console.log('Asset ID:', asset.id);
  } catch (error) {
    console.error('เกิดข้อผิดพลาดในการบันทึกลงแกลเลอรีหลัก:', error);
  }
};
```

---

## 11.7 ระบบจัดการไฟล์แบบ Cloud Storage Network ผ่านบริการ Supabase Storage

เมื่อต้องการให้รูปโปรไฟล์สามารถซิงก์และแสดงผลข้ามอุปกรณ์ของผู้ใช้งานคนอื่นหรือนำไปแสดงผลบนระบบเว็บไซต์ ข้อมูลรูปภาพจึงไม่อาจจัดเก็บไว้เฉพาะในเครื่องเพียงจุดเดียวได้ ผู้พัฒนาจำเป็นต้องอัปโหลดไฟล์ผ่านระบบเครือข่ายขึ้นไปจัดเก็บบนเซิร์ฟเวอร์คลาวด์ เช่น บริการ Supabase Storage Buckets (Supabase, 2024)

เนื่องจากรันไทม์ของ React Native มีข้อจำกัดในการจัดการออบเจกต์ชนิด `Blob` หรือ `File` แตกต่างจากเว็บเบราว์เซอร์บนคอมพิวเตอร์ แนวทางมาตรฐานที่มีความเสถียรสูงสุดคือการอ่านเนื้อหาไฟล์จากดิสก์ในรูปแบบสตริงรหัส Base64 ด้วย `expo-file-system` จากนั้นจึงแปลงรหัสดังกล่าวให้เป็นข้อมูลไบนารีชนิด `ArrayBuffer` ก่อนส่งอัปโหลดผ่าน API ของ Supabase

### 1) การติดตั้งไลบรารีแปลงข้อมูล Base64

```bash
npm install base64-js
```

### 2) กระบวนการอัปโหลดไฟล์แบบอะซิงโครนัสขึ้น Supabase Storage

ก่อนส่งคำสั่งอัปโหลด ผู้พัฒนาต้องเข้าไปสร้างพื้นที่จัดเก็บไฟล์หรือ Bucket บนแผงควบคุมของ Supabase เช่น กำหนดชื่อเป็น `avatars` พร้อมตั้งค่านโยบายความปลอดภัย RLS ให้อนุญาตการอัปโหลดและการอ่านไฟล์สาธารณะให้เรียบร้อย

```tsx
import { supabase } from '../lib/supabase';
import * as FileSystem from 'expo-file-system';
import { decode } from 'base64-js';

const uploadToSupabaseCloud = async (localFileUri: string): Promise<string | null> => {
  try {
    // 1. อ่านข้อมูลไฟล์ภาพจากเครื่องปลายทางออกมาเป็น Base64 String
    const base64Data = await FileSystem.readAsStringAsync(localFileUri, {
      encoding: FileSystem.EncodingType.Base64,
    });

    // 2. แปลงสตริงรหัส Base64 ให้กลายเป็น ArrayBuffer
    const arrayBuffer = decode(base64Data);

    // 3. กำหนดชื่อและพาธปลายทางที่จะบันทึกไว้ในระบบคลาวด์
    const fileName = `profile_${Date.now()}.jpg`;
    const filePath = `user_avatar/${fileName}`;

    // 4. สั่งส่งอัปโหลด (Upload) ข้อมูลขึ้นไปฝากที่คลาวด์บัคเก็ต 'avatars'
    const { data, error } = await supabase.storage
      .from('avatars') // ระบุชื่อ Bucket เป้าหมาย
      .upload(filePath, arrayBuffer, {
        contentType: 'image/jpeg',
        upsert: true // หากเจอพาธเดียวกันให้สั่งเขียนทับทันที
      });

    if (error) {
      throw error;
    }

    // 5. ดึงข้อมูลที่อยู่พาธ URL สาธารณะ (Public URL) สำหรับนำไปใช้เรนเดอร์แสดงผล
    const { data: publicUrlData } = supabase.storage
      .from('avatars')
      .getPublicUrl(filePath);

    console.log('อัปโหลดขึ้นคลาวด์สำเร็จ! ลิงก์รูปภาพสาธารณะคือ:', publicUrlData.publicUrl);
    return publicUrlData.publicUrl; // ลิงก์ตรงที่นำไปส่งต่อให้ API อื่นใช้งานได้ทั่วโลก

  } catch (error: any) {
    console.error('ไม่สามารถส่งข้อมูลขึ้นระบบคลาวด์ได้:', error.message || error);
    return null;
  }
};
```

---

## สรุปเปรียบเทียบระบบจัดเก็บไฟล์ทั้ง 3 รูปแบบ

| รูปแบบการจัดเก็บ | พื้นที่จัดเก็บข้อมูล | ขอบเขตการเข้าถึงข้อมูล | ความคงทนถาวรของไฟล์ |
| --- | --- | --- | --- |
| **1) Private Sandbox** | โฟลเดอร์เอกสารภายในแอป (`documentDirectory`) | จำกัดเฉพาะแอปพลิเคชันของตนเองเท่านั้น | คงอยู่ในเครื่องจนกว่าจะถอนการติดตั้งแอปพลิเคชัน |
| **2) Shared Storage** | คลังสื่อหลักของอุปกรณ์ (`expo-media-library`) | แบ่งปันร่วมกับแอปพลิเคชันอื่นภายในเครื่องเดียวกัน | คงอยู่ในเครื่องจนกว่าผู้ใช้งานจะสั่งลบออกจากคลังภาพ |
| **3) Cloud Storage** | เซิร์ฟเวอร์คลาวด์ (`Supabase Storage`) | เข้าถึงข้ามอุปกรณ์ผ่านเครือข่ายอินเทอร์เน็ตด้วย URL | คงอยู่บนเซิร์ฟเวอร์จนกว่าจะมีคำสั่งลบผ่านระบบหลังบ้าน |

---

## 11.8 สรุปท้ายบทเรียน

การเข้าถึงกล้องถ่ายรูปและคลังภาพภายในสมาร์ทโฟนจำเป็นต้องปฏิบัติตามกลไกการขออนุญาตสิทธิ์ของระบบปฏิบัติการอย่างเคร่งครัด โดยใช้ Hook `useCameraPermissions` จากแพ็คเกจ `expo-camera` สำหรับการเปิดแสดงผลพรีวิวสดผ่านคอมโพเนนต์ `CameraView` ซึ่งสามารถสลับมุมเลนส์ด้วยพร็อพส์ `facing` และถ่ายภาพนิ่งด้วยเมธอด `takePictureAsync` ในขณะที่การดึงรูปภาพเดิมจากอัลบั้มเครื่องดำเนินการผ่านคำสั่ง `launchImageLibraryAsync` ของไลบรารี `expo-image-picker`

ในด้านสถาปัตยกรรมการจัดเก็บไฟล์ เนื่องจากไฟล์ภาพที่ได้จากกล้องหรือตัวเลือกภาพจะถูกวางไว้ในโฟลเดอร์แคชชั่วคราวซึ่งเสี่ยงต่อการถูกลบโดยระบบปฏิบัติการ ผู้พัฒนาจึงต้องเลือกใช้กลยุทธ์การจัดเก็บให้สอดคล้องกับวัตถุประสงค์ทั้งสามระดับ ได้แก่ การใช้ `expo-file-system` คัดลอกไฟล์เข้าสู่ `documentDirectory` เพื่อเก็บไว้ใช้เฉพาะภายในแอปพลิเคชันอย่างถาวร การใช้ `expo-media-library` สร้างสินทรัพย์ภาพลงสู่คลังภาพส่วนกลางเพื่อให้แอปพลิเคชันอื่นในเครื่องเข้าถึงร่วมกันได้ และการแปลงไฟล์เป็นรหัส Base64 ร่วมกับ `ArrayBuffer` เพื่ออัปโหลดขึ้นสู่ Supabase Storage สำหรับการเผยแพร่และซิงก์ข้อมูลรูปภาพข้ามอุปกรณ์ผ่านเครือข่ายอินเทอร์เน็ต

---

## 11.9 แหล่งข้อมูลอ้างอิง

* Expo. (2024). *Camera*. จาก https://docs.expo.dev/versions/v54.0.0/sdk/camera/
* Expo. (2024). *FileSystem*. จาก https://docs.expo.dev/versions/v54.0.0/sdk/filesystem/
* Expo. (2024). *ImagePicker*. จาก https://docs.expo.dev/versions/v54.0.0/sdk/imagepicker/
* Expo. (2024). *MediaLibrary*. จาก https://docs.expo.dev/versions/v54.0.0/sdk/medialibrary/
* Supabase. (2024). *Supabase Storage Quickstart*. จาก https://supabase.com/docs/guides/storage

---

← [ย้อนกลับแผนการสอน 01-lesson-plan.md](./01-lesson-plan.md) | [กลับหน้าสารบัญหลัก (Course Index)](../README.md) | [ทำแบบทดสอบถัดไป 03-quiz.md](./03-quiz.md) →
