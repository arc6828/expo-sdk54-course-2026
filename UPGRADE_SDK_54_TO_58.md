# คู่มือคำสั่งอัปเกรด Expo SDK ทีละเวอร์ชัน (SDK 54 → SDK 58)

เอกสารนี้รวบรวมชุดคำสั่งสำหรับอัปเกรดโปรเจกต์จาก **Expo SDK 54** (ปัจจุบันใน `package.json`) ไปสู่ **Expo SDK 58** (`58.1.3` รุ่นเสถียรล่าสุด) แบบทีละเวอร์ชัน (`54` → `55` → `56` → `57` → `58`) เพื่อให้ตรวจสอบและแยกจุดที่เกิดปัญหาในแต่ละรุ่นได้ง่าย

---

## 0. เตรียมความพร้อมก่อนเริ่มอัปเกรด

### กรณีรันผ่าน Windows PowerShell (แนะนำรันคำสั่งนี้ก่อน)
หาก PowerShell แจ้งเตือน `running scripts is disabled on this system` เมื่อพิมพ์ `npm` หรือ `npx` ให้ปลดล็อกเฉพาะหน้าต่างปัจจุบันชั่วคราวด้วยคำสั่งนี้ (หรือเปลี่ยนไปใช้ Command Prompt `cmd` แทน):

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### ติดตั้ง `node_modules` เริ่มต้น (จำเป็นหากเพิ่ง Clone โปรเจกต์มาใหม่และยังไม่มีโฟลเดอร์ `node_modules`)
เนื่องจากคำสั่ง `npx expo install` ต้องอ่านโมดูล `expo` จากใน `node_modules` ก่อน จึงต้องรัน `npm install` 1 ครั้งก่อนเริ่มอัปเกรด:

```bash
npm install
```

### สำรองงานหรือแยก Git Branch (ทางเลือกแนะนำ)

```bash
git checkout -b upgrade/sdk-58
```

---

## 1. อัปเกรดจาก SDK 54 → SDK 55

```bash
# 1.1 อัปเกรดแพ็กเกจหลัก expo เป็น SDK 55
npx expo install expo@^55.0.0

# 1.2 ปรับเวอร์ชันไลบรารีทั้งหมดใน package.json ให้ตรงกับ SDK 55
npx expo install --fix

# 1.3 ตรวจสอบความเข้ากันได้และการตั้งค่าของโปรเจกต์
npx expo-doctor@latest

# 1.4 ตรวจสอบ TypeScript ว่ามี API ใดเปลี่ยนหรือไม่
npx tsc --noEmit

# 1.5 ล้างแคช Metro แล้วทดลองรันเซิร์ฟเวอร์ (ตรวจสอบเสร็จกด Ctrl + C เพื่อไปขั้นถัดไป)
npx expo start --clear

# (ทางเลือก) บันทึกจุดพักเมื่อผ่าน SDK 55 เรียบร้อย
git add package.json package-lock.json app.json
git commit -m "chore: upgrade to Expo SDK 55"
```

> **บันทึกสิ่งที่ต้องแก้ใน SDK 55 (ดำเนินการแก้ไขใน `app.json` แล้ว):**
> - **ปัญหาที่พบจาก `expo-doctor`:**
>   1. `Field: android.edgeToEdgeEnabled - Additional property "edgeToEdgeEnabled" is not allowed.`
>   2. `Field: newArchEnabled - Additional property "newArchEnabled" is not allowed.`
> - **สาเหตุ:** ตั้งแต่ Expo SDK 55 (React Native 0.83+) ทั้ง **New Architecture** และโหมด **Edge-to-Edge บน Android** ถูกบังคับเปิดเป็นค่ามาตรฐานถาวรแล้ว จึงถอดทั้ง 2 คีย์นี้ออกจาก Schema ของ `app.json`
> - **การแก้ไข:** ลบบรรทัด `"newArchEnabled": true,` และ `"edgeToEdgeEnabled": true,` ออกจากไฟล์ `app.json` (ผลตรวจ `expo-doctor` ผ่านครบ `20/20`)

---

## 2. อัปเกรดจาก SDK 55 → SDK 56

```bash
# 2.1 อัปเกรดแพ็กเกจหลัก expo เป็น SDK 56
npx expo install expo@^56.0.0

# 2.2 ปรับเวอร์ชันไลบรารีทั้งหมดใน package.json ให้ตรงกับ SDK 56
npx expo install --fix

# 2.2.1 ถอนแพ็กเกจ @react-navigation/* ที่ติดมาจากเทมเพลตเดิมออก (ตั้งแต่ SDK 56+ expo-router ไม่ให้ลงคู่กัน)
npm uninstall @react-navigation/bottom-tabs @react-navigation/elements @react-navigation/native

# 2.3 ตรวจสอบความเข้ากันได้และการตั้งค่าของโปรเจกต์
npx expo-doctor@latest

# 2.4 ตรวจสอบ TypeScript
npx tsc --noEmit

# 2.5 ล้างแคช Metro แล้วทดลองรันเซิร์ฟเวอร์ (กด Ctrl + C เมื่อตรวจเสร็จ)
npx expo start --clear

# (ทางเลือก) บันทึกจุดพักเมื่อผ่าน SDK 56
git add package.json package-lock.json
git commit -m "chore: upgrade to Expo SDK 56"
```

> **บันทึกสิ่งที่ต้องแก้ใน SDK 56:**
> 1. **`@react-navigation/*` ซ้ำซ้อนกับ `expo-router`:** ตั้งแต่ SDK 56 เป็นต้นไป `expo-router` จัดการระบบนำทางภายในตัวเองและไม่อนุญาตให้ติดตั้ง `@react-navigation/*` เป็น Direct Dependency คู่กัน ให้รัน `npm uninstall @react-navigation/bottom-tabs @react-navigation/elements @react-navigation/native` (ตรวจโค้ดใน `app/` แล้วไม่มีการ import โดยตรง)
> 2. **คำเตือน `Hermes V1 regressions` บน `expo@56.0.24`:** เป็นบั๊กของเอนจิน Hermes ในรุ่น SDK 56 เอง ซึ่ง Expo แนะนำให้ขยับต่อไปยัง **SDK 57 (`57.0.9+`)** เมื่ออัปเกรดไปขั้นตอนที่ 3 คำเตือนนี้จะหายไปอัตโนมัติ

---

## 3. อัปเกรดจาก SDK 56 → SDK 57

```bash
# 3.1 อัปเกรดแพ็กเกจหลัก expo เป็น SDK 57
npx expo install expo@^57.0.0

# 3.2 ปรับเวอร์ชันไลบรารีทั้งหมดใน package.json ให้ตรงกับ SDK 57
npx expo install --fix

# 3.3 ตรวจสอบความเข้ากันได้และการตั้งค่าของโปรเจกต์
npx expo-doctor@latest

# 3.4 ตรวจสอบ TypeScript
npx tsc --noEmit

# 3.5 ล้างแคช Metro แล้วทดลองรันเซิร์ฟเวอร์ (กด Ctrl + C เมื่อตรวจเสร็จ)
npx expo start --clear

# (ทางเลือก) บันทึกจุดพักเมื่อผ่าน SDK 57
git add package.json package-lock.json
git commit -m "chore: upgrade to Expo SDK 57"
```

---

## 4. อัปเกรดจาก SDK 57 → SDK 58 (รุ่นเสถียรล่าสุด)

```bash
# 4.1 อัปเกรดแพ็กเกจหลัก expo เป็น SDK 58 (ล่าสุด 58.1.3)
npx expo install expo@^58.0.0

# 4.2 ปรับเวอร์ชันไลบรารีทั้งหมดใน package.json ให้ตรงกับ SDK 58
npx expo install --fix

# 4.2.1 กรณีติด ERESOLVE (expo-router 57 ชนกับ expo-symbols 58 จาก package-lock เดิม) ให้ล้างแล้วลงสะอาด:
# - สำหรับ Command Prompt (cmd):
rmdir /s /q node_modules & del package-lock.json
# - หรือสำหรับ PowerShell:
# Remove-Item -Recurse -Force node_modules, package-lock.json

npm install
npx expo install --fix

# 4.3 ตรวจสอบความสมบูรณ์ของโปรเจกต์รอบสุดท้าย
npx expo-doctor@latest

# 4.4 ตรวจสอบ TypeScript และทดสอบการสร้าง Bundle
npx tsc --noEmit

# 4.5 ล้างแคช Metro แล้วเปิดเซิร์ฟเวอร์ทดสอบผ่าน Expo Go / Emulator
npx expo start --clear

# (ทางเลือก) บันทึกการอัปเกรดเป็น SDK 58
git add package.json package-lock.json
git commit -m "chore: upgrade to Expo SDK 58"
```

---

## 5. การปรับโครงสร้างโปรเจกต์ให้ตรงกับ Original Template ของ SDK 58 (`src/app/`)

ตั้งแต่ SDK 55–58 เป็นต้นมา เทมเพลตมาตรฐานของ `npx create-expo-app@latest` (`expo-template-default@58.0.39`) จะวางซอร์สโค้ดทั้งหมดไว้ภายใต้โฟลเดอร์ `src/` เพื่อให้รากโปรเจกต์สะอาด โดยมีขั้นตอนปรับโครงสร้างที่ได้ดำเนินการไปแล้วดังนี้

### 5.1 ย้ายโฟลเดอร์ `app/` เข้าไปไว้ใน `src/app/` และล้างแคช `.expo/`
*(ข้อควรระวัง: ห้ามมีทั้ง `app/` ที่ราก และ `src/app/` พร้อมกัน เพราะ Expo Router จะยึด `src/app/` เป็นหลักและเพิกเฉย `app/` ที่ราก ส่วนโฟลเดอร์ `assets/` และ `scripts/` ให้คงไว้ที่รากโปรเจกต์ตามเดิม)*

**สำหรับ Command Prompt (`cmd`):**
```cmd
mkdir src
move app src\app
if exist .expo rmdir /s /q .expo
```

**สำหรับ PowerShell:**
```powershell
New-Item -ItemType Directory -Force -Path "src"
Move-Item -Path "app" -Destination "src/app"
if (Test-Path ".expo") { Remove-Item -Recurse -Force ".expo" }
```

- อัปเดตไฟล์ `src/app/index.tsx` และ `src/app/_layout.tsx` ให้ตรงกับรูปแบบเริ่มต้นหลัง `reset-project` ของ SDK 58:
  ```tsx
  // src/app/index.tsx
  import { Text, View, StyleSheet } from "react-native";

  export default function Index() {
    return (
      <View style={styles.container}>
        <Text>Edit src/app/index.tsx to edit this screen.</Text>
      </View>
    );
  }

  const styles = StyleSheet.create({
    container: {
      flex: 1,
      alignItems: "center",
      justifyContent: "center",
    },
  });
  ```

### 5.2 อัปเดต Path Alias ใน `tsconfig.json`
เปลี่ยน `"@/*"` จาก `["./*"]` ไปชี้ที่ `["./src/*"]` และเพิ่ม `"@/assets/*": ["./assets/*"]` เพื่อให้เรียกใช้ไฟล์ใน `assets/` ที่รากโปรเจกต์ได้ตามมาตรฐาน SDK 58:

```json
{
  "extends": "expo/tsconfig.base",
  "compilerOptions": {
    "strict": true,
    "paths": {
      "@/*": [
        "./src/*"
      ],
      "@/assets/*": [
        "./assets/*"
      ]
    }
  },
  "include": [
    "**/*.ts",
    "**/*.tsx",
    ".expo/types/**/*.ts",
    "expo-env.d.ts"
  ]
}
```

### 5.3 เพิ่มไฟล์ `scripts/reset-project.js` รุ่น SDK 58
- เพิ่มสคริปต์ `scripts/reset-project.js` ของรุ่น SDK 58 เพื่อให้คำสั่ง `npm run reset-project` ล้างและสร้างโครงสร้างเริ่มต้นที่ `src/app/` แทน `app/` เดิม (โดยปรับ `oldDirs = ["src"]` เพื่อไม่ให้ลบสคริปต์อื่นในโฟลเดอร์ `scripts/`)

### 5.4 ปรับค่า `web.output` ใน `app.json`
- เปลี่ยนค่า `"web.output"` ใน `app.json` จาก `"static"` เป็น `"server"` เพื่อให้ตรงกับค่าเริ่มต้นของ `expo-template-default` รุ่น SDK 58:
  ```json
  "web": {
    "output": "server",
    "favicon": "./assets/images/favicon.png"
  }
  ```

### 5.5 ตรวจสอบความถูกต้องหลังย้ายโครงสร้าง
```bash
npx expo-doctor@latest   # ผลลัพธ์: 20/20 checks passed. No issues detected!
npx tsc --noEmit         # ผลลัพธ์: ผ่าน 100% ไม่มีข้อผิดพลาด TypeScript
```

---

## 6. คำสั่งเสริม (กรณีพบปัญหาหรือต้องการลงไลบรารีครบทั้ง 13 บทเรียน)

### 6.1 กรณีติดปัญหา Peer Dependency ขัดแย้งระหว่างทาง
หาก `npm` ฟ้อง `ERESOLVE` ตอนขยับข้ามรุ่น (เช่นแพ็กเกจเสริมที่ไม่ได้อยู่ในตระกูล Expo เช่น `@mohtasham/md-to-docx` ขัดกับเวอร์ชัน React/TypeScript):

```cmd
:: สำหรับ Command Prompt (cmd)
rmdir /s /q node_modules & del package-lock.json
npm install
npx expo install --fix
```

```powershell
# สำหรับ PowerShell
Remove-Item -Recurse -Force node_modules, package-lock.json
npm install
npx expo install --fix
```

### 6.2 กรณีมีโฟลเดอร์เนทีฟ `android/` หรือ `ios/` อยู่ในโปรเจกต์

```bash
npx expo prebuild --clean
```

### 6.3 คำสั่งติดตั้งไลบรารีเพิ่มเติมให้ครบตามเนื้อหาบทที่ 1–13 (สำหรับทดสอบโค้ดทุกบทบน SDK 58)

```bash
npx expo install @react-native-async-storage/async-storage expo-location react-native-maps expo-sensors @supabase/supabase-js react-native-url-polyfill expo-camera expo-image-picker expo-file-system expo-media-library expo-secure-store base64-js
```

---

## ลิงก์เอกสารอ้างอิงการอัปเกรดของ Expo

- คู่มือขั้นตอนการอัปเกรดอย่างเป็นทางการ: https://docs.expo.dev/workflow/upgrading-expo-sdk-walkthrough/
- รายละเอียดความเปลี่ยนแปลงแยกตามรุ่น (Changelog): https://expo.dev/changelog
- เอกสาร API รุ่นล่าสุด (SDK 58): https://docs.expo.dev/versions/latest/
