# ปฏิบัติการบทที่ 3 การสร้างหน้าจอโปรไฟล์และฟอร์มตอบรับข้อมูลผู้ใช้งาน

ปฏิบัติการนี้มุ่งเน้นการฝึกทักษะประยุกต์ใช้คอมโพเนนต์พื้นฐานของ React Native ร่วมกับการแยกสร้างคอมโพเนนต์ย่อยที่กำหนดขึ้นเอง (Custom Component) และการตรวจสอบชนิดข้อมูลด้วย TypeScript Interface เพื่อพัฒนาหน้าจอระบบจัดการข้อมูลโปรไฟล์พร้อมบัตรแสดงผลตัวอย่างแบบโต้ตอบ (Profile Form with Live Preview Card)

---

## 1) วัตถุประสงค์การเรียนรู้
1.1) สามารถใช้คอมโพเนนต์ `SafeAreaView` และ `ScrollView` เพื่อจัดระเบียบหน้าจอที่มีเนื้อหายาวโดยไม่ทับซ้อนบริเวณขอบหน้าจอได้
1.2) สามารถใช้คอมโพเนนต์ `Image` ในการแสดงผลรูปภาพจากเครือข่ายอินเทอร์เน็ตได้อย่างถูกต้องตามข้อกำหนด
1.3) สามารถประยุกต์ใช้คอมโพเนนต์ `TextInput` ในการรับข้อมูลหลายรูปแบบพร้อมควบคุมพฤติกรรมของแป้นพิมพ์ได้
1.4) สามารถสร้างปุ่มกดที่ปรับเปลี่ยนรูปแบบการแสดงผลขณะสัมผัสด้วยคอมโพเนนต์ `Pressable` และสถานะ `{ pressed }` ได้
1.5) สามารถแยกสร้าง Custom Component พร้อมประกาศ TypeScript Interface เพื่อกำกับชนิดข้อมูลของ Props ได้อย่างเป็นระบบ

---

## 2) โจทย์และข้อกำหนดปฏิบัติการ (Requirements)
ผู้เรียนต้องจัดสร้างโฟลเดอร์สำหรับเก็บคอมโพเนนต์ย่อยและเขียนซอร์สโค้ดเชื่อมโยงการทำงานเข้ากับหน้าจอหลักในไฟล์ `app/index.tsx` ตามข้อกำหนดต่อไปนี้

### โครงสร้างการจัดแสดงข้อมูลเลย์เอาต์
2.1) ใช้คอมโพเนนต์ `SafeAreaView` ห่อหุ้มโครงสร้างนอกสุดของหน้าจอเพื่อป้องกันเนื้อหาทับซ้อนกับพื้นที่รอยบากและแถบสถานะของอุปกรณ์
2.2) ใช้คอมโพเนนต์ `ScrollView` ครอบเนื้อหาทั้งหมดภายในหน้าจอเพื่อให้ผู้ใช้งานสามารถเลื่อนหน้าจอขึ้นลงได้สะดวกขณะเปิดแป้นพิมพ์ป้อนข้อมูล
2.3) แยกสร้างบัตรแสดงผลข้อมูลโปรไฟล์เป็น Custom Component ชื่อ `ProfileCard` ในไฟล์ `components/ProfileCard.tsx` โดยกำหนดโครงสร้าง Props ด้วย TypeScript Interface ที่ประกอบด้วย `avatarUrl: string`, `name: string`, `role: string`, `statusText?: string` และ `onPressCard?: () => void` พร้อมแสดงรูปภาพทรงกลมด้วยคอมโพเนนต์ `Image` คู่กับชื่อ ตำแหน่งงาน และข้อความสถานะ
2.4) สร้างส่วนแบบฟอร์มแก้ไขข้อมูลโปรไฟล์ด้วยคอมโพเนนต์ `TextInput` จำนวน 4 ช่อง ได้แก่ ช่องรับค่าที่อยู่ URL ของรูปภาพซึ่งกำหนดแป้นพิมพ์สำหรับเว็บและปิดการแปลงตัวพิมพ์ใหญ่อัตโนมัติ ช่องรับชื่อและนามสกุล ช่องรับตำแหน่งงาน และช่องรับข้อความสถานะแบบหลายบรรทัด
2.5) สร้างปุ่มบันทึกการอัปเดตข้อมูลด้วยคอมโพเนนต์ `Pressable` ที่มีการปรับระดับสีพื้นหลังให้เข้มขึ้นและย่อสัดส่วนลงเล็กน้อยในจังหวะที่นิ้วมือของผู้ใช้งานกดสัมผัสปุ่ม

---

## 3) ขั้นตอนการลงมือปฏิบัติ (Step-by-Step Tutorial)

### ขั้นตอนที่ 1 แนวทางการสร้าง Custom Component และกำหนด TypeScript Interface
สร้างโฟลเดอร์ชื่อ `components` ที่ระดับรากของโครงการ และสร้างไฟล์ `components/ProfileCard.tsx` โดยดำเนินการตามคำแนะนำต่อไปนี้
1) ประกาศอินเทอร์เฟซชื่อ `ProfileCardProps` เพื่อกำหนดชนิดข้อมูลของพร็อพส์ที่รับเข้ามา ได้แก่ `avatarUrl`, `name` และ `role` เป็นชนิด `string` ส่วน `statusText` และฟังก์ชัน `onPressCard` ให้กำหนดเป็นคุณสมบัติทางเลือก (Optional Props) พร้อมกำหนดค่าเริ่มต้นให้กับ `statusText` กรณีไม่ได้ส่งค่ามา
2) ตรวจสอบความถูกต้องของค่า `avatarUrl` ด้วยเมธอด `.trim()` หากผู้ใช้ลบข้อความจนว่างเปล่าให้สลับไปใช้ลิงก์รูปภาพสำรองแทน เพื่อป้องกันข้อผิดพลาดในการโหลดภาพจากเครือข่าย
3) ใช้คอมโพเนนต์ `<Pressable>` เป็นกรอบนอกสุดของการ์ดโดยผูกพร็อพส์ `onPress` เข้ากับ `onPressCard` และเขียนฟังก์ชันสไตล์รับค่า `{ pressed }` เพื่อปรับค่าความโปร่งใส `opacity` และย่อขนาดด้วย `transform` เล็กน้อยขณะสัมผัส
4) ภายในกรอบการ์ดจัดเรียงแบบแนวนอน วางรูปโปรไฟล์ด้วย `<Image source={{ uri }} />` ขนาดความกว้างและความสูง `80` พิกเซล กำหนด `borderRadius` เท่ากับ `40` เพื่อให้แสดงผลเป็นวงกลมสมบูรณ์ และวางกลุ่ม `<View>` ด้านขวาสำหรับแสดงชื่อ ตำแหน่งงาน และข้อความสถานะ

---

### ขั้นตอนที่ 2 แนวทางการจัดหน้าจอหลักและผูกสถานะแบบฟอร์มใน `app/index.tsx`
เปิดไฟล์ `app/index.tsx` เพื่อพัฒนาหน้าจอหลักและเชื่อมโยงข้อมูลเข้ากับ `ProfileCard` ตามแนวทางต่อไปนี้
1) ประกาศตัวแปรสถานะด้วย `useState` สำหรับผูกค่ากับช่องกรอกข้อมูลทั้ง 4 ช่อง (ชื่อ ตำแหน่งงาน ลิงก์รูปภาพ และสถานะ) แยกออกจากตัวแปรสถานะออบเจกต์ `savedData` ที่เก็บข้อมูลซึ่งยืนยันการบันทึกแล้ว เพื่อให้การ์ดพรีวิวอัปเดตเฉพาะเมื่อผู้ใช้กดปุ่มบันทึกเท่านั้น
2) ห่อหุ้มโครงสร้างหน้าจอด้วย `<SafeAreaView>` และ `<ScrollView>` จากนั้นนำคอมโพเนนต์ `<ProfileCard />` มาวางแสดงผลด้านบนโดยส่งค่าจาก `savedData` เข้าไปทางพร็อพส์ และผูกเหตุการณ์กดการ์ดให้เรียก `Alert.alert` แสดงข้อความสถานะปัจจุบัน
3) สร้างส่วนแบบฟอร์มประกอบด้วย `<TextInput>` จำนวน 4 ช่อง โดยช่องลิงก์รูปภาพให้ตั้งค่า `keyboardType` เป็น `'url'` ร่วมกับ `autoCapitalize` ค่า `'none'` และ `autoCorrect` เป็น `false` ส่วนช่องข้อความสถานะให้เปิดใช้งานโหมดหลายบรรทัดด้วยพร็อพส์ `multiline` และกำหนด `textAlignVertical` เป็น `'top'` ในสไตล์ชีทเพื่อให้ข้อความชิดขอบบนบนระบบ Android
4) สร้างปุ่มกดยืนยันการบันทึกด้านล่างสุดด้วย `<Pressable>` ที่เปลี่ยนเฉดสีพื้นหลังเมื่ออยู่ในสถานะ `pressed` เมื่อกดปุ่มให้นำค่าจากช่องกรอกทั้งหมดไปบันทึกลงใน `savedData` พร้อมแสดงกล่องข้อความยืนยันความสำเร็จด้วย `Alert.alert`

---

## 4. โค้ดเฉลยฉบับสมบูรณ์ (Complete Solution)

ด้านล่างนี้คือไฟล์โค้ดเฉลยฉบับรันได้จริง ประกอบด้วยโค้ดแยกตามโครงสร้างย่อย เพื่อให้ผู้เรียนสามารถประยุกต์ทำปฏิบัติการและนำโครงสร้างนี้ไปรันผลลัพธ์ผ่านหน้าจอจำลองได้ทันที:

### 4.1 ซอร์สโค้ดไฟล์คอมโพเนนต์: `components/ProfileCard.tsx`
```tsx
import { View, Text, Image, StyleSheet, Pressable } from 'react-native';

export interface ProfileCardProps {
  avatarUrl: string;
  name: string;
  role: string;
  statusText?: string;
  onPressCard?: () => void;
}

export default function ProfileCard({
  avatarUrl,
  name,
  role,
  statusText = 'ไม่มีข้อความอัปเดตสถานะ',
  onPressCard
}: ProfileCardProps) {
  
  const validAvatar = avatarUrl.trim() !== '' 
    ? avatarUrl 
    : 'https://images.unsplash.com/photo-1535713875002-d1d0cf377fde?w=150';

  return (
    <Pressable 
      onPress={onPressCard}
      style={({ pressed }) => [
        styles.card,
        { opacity: pressed ? 0.95 : 1.0, transform: [{ scale: pressed ? 0.99 : 1.0 }] }
      ]}
    >
      <Image source={{ uri: validAvatar }} style={styles.avatar} />
      <View style={styles.infoContainer}>
        <Text style={styles.nameText}>{name}</Text>
        <Text style={styles.roleText}>{role}</Text>
        <View style={styles.statusBox}>
          <Text style={styles.statusLabelText}>สเตตัสปัจจุบัน:</Text>
          <Text style={styles.statusText}>{statusText}</Text>
        </View>
      </View>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: '#1e293b',
    borderRadius: 16,
    padding: 16,
    flexDirection: 'row',
    alignItems: 'center',
    borderWidth: 1,
    borderColor: '#334155',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.1,
    shadowRadius: 6,
    elevation: 4,
    marginVertical: 12,
  },
  avatar: {
    width: 80,
    height: 80,
    borderRadius: 40,
    backgroundColor: '#334155',
  },
  infoContainer: {
    flex: 1,
    marginLeft: 16,
  },
  nameText: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#ffffff',
  },
  roleText: {
    fontSize: 14,
    color: '#38bdf8',
    marginTop: 2,
  },
  statusBox: {
    marginTop: 8,
    borderTopWidth: 1,
    borderTopColor: '#334155',
    paddingTop: 6,
  },
  statusLabelText: {
    fontSize: 10,
    color: '#94a3b8',
    textTransform: 'uppercase',
  },
  statusText: {
    fontSize: 12,
    color: '#cbd5e1',
    fontStyle: 'italic',
    marginTop: 2,
  },
});
```

### 4.2 ซอร์สโค้ดหน้าจอแอปหลัก: `app/index.tsx`
```tsx
import { useState } from 'react';
import { 
  StyleSheet, 
  Text, 
  View, 
  TextInput, 
  Pressable, 
  SafeAreaView, 
  ScrollView, 
  Alert 
} from 'react-native';
import ProfileCard from '../components/ProfileCard';

export default function App() {
  const [name, setName] = useState('สมชาย ใจดี');
  const [role, setRole] = useState('Full Stack Developer');
  const [avatar, setAvatar] = useState('https://images.unsplash.com/photo-1535713875002-d1d0cf377fde?w=150');
  const [status, setStatus] = useState('กำลังเรียนรู้ React Native Expo SDK 54');

  const [savedData, setSavedData] = useState({
    name: 'สมชาย ใจดี',
    role: 'Full Stack Developer',
    avatar: 'https://images.unsplash.com/photo-1535713875002-d1d0cf377fde?w=150',
    status: 'กำลังเรียนรู้ React Native Expo SDK 54'
  });

  const handleUpdate = () => {
    setSavedData({ name, role, avatar, status });
    Alert.alert('อัปเดตสำเร็จ', 'ข้อมูลโปรไฟล์ได้รับการบันทึกบนเครื่องสมบูรณ์');
  };

  return (
    <SafeAreaView style={styles.safeArea}>
      <ScrollView contentContainerStyle={styles.scrollContainer}>
        
        <Text style={styles.pageTitle}>ระบบจัดการโปรไฟล์ผู้ใช้</Text>
        <Text style={styles.sectionTitle}>การ์ดแสดงผลปัจจุบัน (Preview)</Text>
        
        <ProfileCard
          name={savedData.name}
          role={savedData.role}
          avatarUrl={savedData.avatar}
          statusText={savedData.status}
          onPressCard={() => Alert.alert('ข้อความสเตตัส', savedData.status)}
        />

        <View style={styles.formContainer}>
          <Text style={styles.sectionTitle}>ฟอร์มกรอกข้อมูลการแก้ไข</Text>
          
          <Text style={styles.label}>URL รูปภาพโปรไฟล์</Text>
          <TextInput
            style={styles.input}
            value={avatar}
            onChangeText={setAvatar}
            placeholder="ใส่ URL รูปภาพโปรไฟล์..."
            keyboardType="url"
            autoCapitalize="none"
            autoCorrect={false}
          />

          <Text style={styles.label}>ชื่อ-นามสกุล</Text>
          <TextInput
            style={styles.input}
            value={name}
            onChangeText={setName}
            placeholder="ป้อนชื่อและนามสกุล..."
          />

          <Text style={styles.label}>ตำแหน่งงาน/บทบาท</Text>
          <TextInput
            style={styles.input}
            value={role}
            onChangeText={setRole}
            placeholder="เช่น UI/UX Designer..."
          />

          <Text style={styles.label}>ข้อความสถานะ (Status Message)</Text>
          <TextInput
            style={[styles.input, styles.textArea]}
            value={status}
            onChangeText={setStatus}
            placeholder="ใส่ข้อความทักทายของคุณ..."
            multiline={true}
            numberOfLines={3}
          />

          <Pressable 
            onPress={handleUpdate}
            style={({ pressed }) => [
              styles.submitButton,
              { 
                backgroundColor: pressed ? '#0369a1' : '#0284c7',
                transform: [{ scale: pressed ? 0.98 : 1.0 }]
              }
            ]}
          >
            <Text style={styles.submitButtonText}>อัปเดตโปรไฟล์</Text>
          </Pressable>

        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safeArea: {
    flex: 1,
    backgroundColor: '#0f172a',
  },
  scrollContainer: {
    padding: 20,
    paddingBottom: 40,
  },
  pageTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#ffffff',
    textAlign: 'center',
    marginBottom: 8,
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#94a3b8',
    marginTop: 12,
    marginBottom: 4,
  },
  formContainer: {
    marginTop: 16,
    backgroundColor: '#1e293b',
    padding: 20,
    borderRadius: 16,
    borderWidth: 1,
    borderColor: '#334155',
  },
  label: {
    color: '#cbd5e1',
    fontSize: 14,
    fontWeight: '500',
    marginTop: 12,
    marginBottom: 6,
  },
  input: {
    backgroundColor: '#0f172a',
    borderWidth: 1,
    borderColor: '#334155',
    borderRadius: 8,
    height: 46,
    paddingHorizontal: 12,
    color: '#ffffff',
    fontSize: 14,
  },
  textArea: {
    height: 80,
    paddingTop: 10,
    textAlignVertical: 'top',
  },
  submitButton: {
    borderRadius: 8,
    height: 48,
    justifyContent: 'center',
    alignItems: 'center',
    marginTop: 20,
  },
  submitButtonText: {
    color: '#ffffff',
    fontSize: 16,
    fontWeight: 'bold',
  },
});
```

---

← [ย้อนกลับแบบทดสอบ 03-quiz.md](./03-quiz.md) | [กลับหน้าสารบัญหลัก (Course Index)](../README.md) | [ศึกษาบทเรียนถัดไป บทที่ 4](../chapter-04-state-props-lists/) →
