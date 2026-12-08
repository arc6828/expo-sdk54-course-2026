# บทที่ 8 การเก็บข้อมูลในเครื่องและการเชื่อมต่อเครือข่าย API (Content)

การพัฒนาแอปพลิเคชันเคลื่อนที่ในระดับใช้งานจริงจำเป็นต้องอาศัยกลไกการจัดเก็บข้อมูลอย่างถาวรควบคู่กับการสื่อสารข้อมูลผ่านเครือข่ายอย่างเป็นระบบ บทเรียนนี้นำเสนอหลักการบันทึกข้อมูลแบบคีย์และค่าลงบนหน่วยความจำถาวรของอุปกรณ์ผ่านไลบรารี AsyncStorage กระบวนการแปลงโครงสร้างออบเจกต์ด้วยมาตรฐาน JSON สถาปัตยกรรมการดึงและส่งข้อมูลร่วมกับเซิร์ฟเวอร์ภายนอกผ่านคำสั่ง Fetch API ทั้งรูปแบบ HTTP GET และ HTTP POST ตลอดจนการจัดการสถานะระหว่างรอโหลด การดักจับข้อผิดพลาดของเครือข่าย และการจดจำโทเค็นการเข้าสู่ระบบ

---

## 8.1 ความเข้าใจและการติดตั้ง AsyncStorage

โดยทั่วไปหากแอปพลิเคชันจัดเก็บตัวแปรข้อมูลไว้ในระดับสถานะ (State) ของ React เพียงอย่างเดียว ข้อมูลเหล่านั้นจะสูญหายทันทีเมื่อผู้ใช้งานปิดแอปพลิเคชันหรือเมื่ออุปกรณ์รีสตาร์ทระบบ เพื่อรักษาความคงอยู่ของข้อมูล (Data Persistence) เช่น การจดจำการตั้งค่าส่วนตัวหรือโทเค็นการยืนยันตัวตน (Auth Token) นักพัฒนาจึงต้องประยุกต์ใช้ระบบจัดเก็บข้อมูลถาวรแบบคีย์และค่า (Key-Value Storage) ภายในตัวเครื่องที่เรียกว่า AsyncStorage (React Native Async Storage, 2024)

### คุณสมบัติหลักของ AsyncStorage

กลไกของ AsyncStorage มีคุณลักษณะสำคัญสามประการ ได้แก่ การทำงานแบบไม่ประสานเวลา (Asynchronous) ซึ่งทำให้ทุกคำสั่งการอ่าน เขียน หรือลบข้อมูลประมวลผลอยู่เบื้องหลังและส่งคืนค่าเป็น Promise โดยไม่ขัดจังหวะการวาดส่วนติดต่อผู้ใช้หรือแอนิเมชันบนหน้าจอ ประการถัดมาคือความคงอยู่ถาวรของข้อมูล (Persistent) ซึ่งบันทึกข้อมูลลงในพื้นที่จัดเก็บของอุปกรณ์จนกว่าจะมีการถอนการติดตั้งแอปพลิเคชันหรือสั่งล้างข้อมูลอย่างชัดเจน และประการสุดท้ายคือข้อกำหนดด้านชนิดข้อมูลที่รองรับเฉพาะข้อความสตริง (String-Only) ดังนั้นหากต้องการจัดเก็บข้อมูลประเภทตัวเลข อาร์เรย์ หรือออบเจกต์ นักพัฒนาจำเป็นต้องแปลงข้อมูลให้อยู่ในรูปสตริงก่อนบันทึกเสมอ

### คำสั่งติดตั้งสำหรับ Expo SDK 54

การติดตั้งไลบรารี AsyncStorage ให้เข้ากันได้กับเวอร์ชันของ Expo SDK 54 สามารถดำเนินการผ่านคำสั่งต่อไปนี้

```bash
npx expo install @react-native-async-storage/async-storage
```

---

## 8.2 การทำงานพื้นฐานกับ AsyncStorage (CRUD Operations)

ในการเขียน อ่าน หรือลบข้อมูลออกจากหน่วยเก็บข้อมูลถาวร นักพัฒนาจำเป็นต้องเรียกใช้เมธอดภายใต้บล็อกคำสั่ง `async/await` ควบคู่กับการดักจับข้อผิดพลาดด้วย `try-catch` เสมอ เพื่อรับประกันว่ากระบวนการเข้าถึงระบบไฟล์เสร็จสมบูรณ์ก่อนนำผลลัพธ์ไปประมวลผลในลำดับถัดไป

### 1) การเขียนหรืออัปเดตข้อมูล (`setItem`)

```tsx
import AsyncStorage from '@react-native-async-storage/async-storage';

const saveData = async (value: string) => {
  try {
    await AsyncStorage.setItem('user_name', value);
    console.log('บันทึกข้อมูลเรียบร้อยแล้ว');
  } catch (error) {
    console.error('บันทึกผิดพลาด:', error);
  }
};
```

### 2) การอ่านข้อมูลเดิมกลับมาใช้ (`getItem`)

```tsx
const loadData = async () => {
  try {
    const value = await AsyncStorage.getItem('user_name');
    if (value !== null) {
      console.log('ข้อมูลที่อ่านได้:', value);
    }
  } catch (error) {
    console.error('อ่านข้อมูลผิดพลาด:', error);
  }
};
```

### 3) การลบข้อมูลบางชิ้น (`removeItem`)

```tsx
const removeData = async () => {
  try {
    await AsyncStorage.removeItem('user_name');
    console.log('ลบข้อมูลสำเร็จ');
  } catch (error) {
    console.error('ลบข้อมูลผิดพลาด:', error);
  }
};
```

---

## 8.3 การบันทึกและดึงข้อมูลออบเจกต์ซับซ้อน (JSON Serialization)

เนื่องจาก AsyncStorage รองรับการจัดเก็บเฉพาะข้อมูลชนิดสตริงเท่านั้น การส่งข้อมูลโครงสร้างซับซ้อนประเภทออบเจกต์ (Object) หรืออาร์เรย์ (Array) เข้าไปบันทึกโดยตรงจะทำให้โครงสร้างข้อมูลภายในสูญหาย นักพัฒนาจึงต้องอาศัยกระบวนการแปลงรูปแบบข้อมูล (JSON Serialization) โดยก่อนการบันทึกต้องแปลงออบเจกต์ให้เป็นข้อความมาตรฐาน JSON ด้วยฟังก์ชัน `JSON.stringify(object)` และภายหลังการดึงข้อมูลกลับมาใช้งานต้องตรวจสอบความมีอยู่ของค่าก่อนแปลงสตริงกลับคืนเป็นออบเจกต์ต้นฉบับด้วยฟังก์ชัน `JSON.parse(string)` ดังแสดงในตัวอย่างต่อไปนี้

```tsx
import AsyncStorage from '@react-native-async-storage/async-storage';

interface UserProfile {
  name: string;
  age: number;
  skills: string[];
}

// 1. ฟังก์ชันบันทึกข้อมูลประเภทออบเจกต์ลงเครื่อง
export const saveUserProfile = async (profile: UserProfile) => {
  try {
    const jsonString = JSON.stringify(profile); // แปลง Object เป็น JSON String
    await AsyncStorage.setItem('user_profile', jsonString);
  } catch (e) {
    console.error('บันทึกออบเจกต์ผิดพลาด:', e);
  }
};

// 2. ฟังก์ชันดึงและแปลงข้อมูลกลับมาเป็นออบเจกต์เดิม
export const getUserProfile = async (): Promise<UserProfile | null> => {
  try {
    const jsonString = await AsyncStorage.getItem('user_profile');
    return jsonString != null ? JSON.parse(jsonString) : null; // แปลง JSON String กลับเป็น Object
  } catch (e) {
    console.error('ดึงออบเจกต์ผิดพลาด:', e);
    return null;
  }
};
```

---

## 8.4 การดึงข้อมูลจาก API ด้วย Fetch (HTTP GET)

นอกเหนือจากการจัดเก็บข้อมูลไว้ภายในอุปกรณ์แล้ว แอปพลิเคชันเคลื่อนที่ส่วนใหญ่จำเป็นต้องแลกเปลี่ยนข้อมูลกับระบบเซิร์ฟเวอร์ส่วนกลางผ่านสถาปัตยกรรม REST API โดยแพลตฟอร์ม Expo รองรับฟังก์ชันมาตรฐาน `fetch()` มาในตัวโดยไม่ต้องติดตั้งไลบรารีเครือข่ายเพิ่มเติม (MDN Web Docs, 2024) ทั้งนี้ ตัวอย่างต่อไปนี้แสดงการส่งคำขอรูปแบบ HTTP GET เพื่อดึงข้อมูลบทความจากเซิร์ฟเวอร์ทดสอบ JSONPlaceholder มาแสดงผล

```tsx
import { useState, useEffect } from 'react';
import { View, Text, ActivityIndicator } from 'react-native';

export default function ApiGetExample() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // ฟังก์ชันดึงข้อมูลแบบ Asynchronous
    const fetchPost = async () => {
      try {
        const response = await fetch('https://jsonplaceholder.typicode.com/posts/1');
        const json = await response.json(); // แปลงการตอบสนองกลับเป็นออบเจกต์
        setData(json);
      } catch (error) {
        console.error('เกิดข้อผิดพลาดในการดึงข้อมูล:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchPost();
  }, []);

  if (loading) return <ActivityIndicator size="large" />;

  return (
    <View style={{ padding: 20 }}>
      {data && (
        <>
          <Text style={{ fontWeight: 'bold', fontSize: 18 }}>{data.title}</Text>
          <Text style={{ marginTop: 10 }}>{data.body}</Text>
        </>
      )}
    </View>
  );
}
```

---

## 8.5 การส่งข้อมูลขึ้นเซิร์ฟเวอร์ด้วย Fetch (HTTP POST)

การสร้างรายการข้อมูลใหม่บนฐานข้อมูลของเซิร์ฟเวอร์ เช่น การส่งแบบฟอร์มลงทะเบียนสมาชิกหรือการสร้างโพสต์บทความใหม่ จะดำเนินการผ่านคำขอรูปแบบ HTTP POST โดยผู้พัฒนาต้องกำหนดออบเจกต์ตัวเลือกในพารามิเตอร์ตัวที่สองของฟังก์ชัน `fetch()` ให้ครบทั้งสามส่วนสำคัญต่อไปนี้

1) คุณสมบัติ `method` กำหนดค่าเป็นสตริง `'POST'` เพื่อระบุรูปแบบคำขอสร้างข้อมูลใหม่
2) คุณสมบัติ `headers` กำหนดข้อมูลส่วนหัวเพื่อระบุชนิดเนื้อหาที่จัดส่ง เช่น `'Content-Type': 'application/json'`
3) คุณสมบัติ `body` บรรจุข้อมูลเพย์โหลดที่ผ่านการแปลงจากออบเจกต์เป็นสตริง JSON ด้วยคำสั่ง `JSON.stringify(data)`

```tsx
import { useState } from 'react';
import { View, TextInput, Button, Alert, ActivityIndicator, StyleSheet } from 'react-native';

export default function SendPostScreen() {
  const [title, setTitle] = useState('');
  const [body, setBody] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async () => {
    if (!title || !body) {
      Alert.alert('กรุณากรอกข้อมูล', 'จำเป็นต้องกรอกทั้งหัวเรื่องและเนื้อหา');
      return;
    }

    try {
      setSubmitting(true);
      
      // ส่งข้อมูล POST Request ไปยังเป้าหมายภายนอก
      const response = await fetch('https://jsonplaceholder.typicode.com/posts', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json; charset=UTF-8',
        },
        body: JSON.stringify({
          title: title,
          body: body,
          userId: 1,
        }),
      });

      if (response.ok) {
        const result = await response.json();
        // แสดงการตอบรับความสำเร็จจากเซิร์ฟเวอร์ (เช่น รหัสไอดี 101)
        Alert.alert('ส่งข้อมูลสำเร็จ!', `สร้างโพสต์ใหม่รหัส ID: ${result.id}`);
        setTitle('');
        setBody('');
      } else {
        throw new Error('เกิดข้อผิดพลาดจากฝั่งเซิร์ฟเวอร์');
      }
    } catch (error: any) {
      Alert.alert('การส่งข้อมูลล้มเหลว', error.message || 'กรุณาตรวจสอบสัญญาณอินเทอร์เน็ต');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <View style={styles.container}>
      <TextInput
        style={styles.input}
        placeholder="กรอกหัวเรื่อง (Title)"
        value={title}
        onChangeText={setTitle}
      />
      <TextInput
        style={[styles.input, styles.textArea]}
        placeholder="กรอกเนื้อหาโพสต์ (Body)"
        value={body}
        onChangeText={setBody}
        multiline
      />
      {submitting ? (
        <ActivityIndicator size="small" color="#38bdf8" />
      ) : (
        <Button title="ส่งโพสต์ขึ้นเซิร์ฟเวอร์" onPress={handleSubmit} />
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: { padding: 20 },
  input: {
    borderWidth: 1,
    borderColor: '#ccc',
    padding: 10,
    borderRadius: 8,
    marginBottom: 12,
  },
  textArea: {
    height: 100,
    textAlignVertical: 'top',
  },
});
```

---

## 8.6 ระบบจัดการสถานะ Loading และการดักจับข้อผิดพลาด (Error Handling)

การออกแบบประสบการณ์ผู้ใช้งานที่ดีสำหรับการเชื่อมต่อเครือข่ายจำเป็นต้องสื่อสารสถานะการทำงานของแอปพลิเคชันให้ผู้ใช้งานรับทราบอย่างชัดเจน พร้อมทั้งเตรียมกลไกรองรับเหตุขัดข้องเมื่อไม่สามารถติดต่อเครื่องแม่ข่ายปลายทางได้

### แนวทางการจัดการสถานะข้อมูล

1) การจัดการสถานะกำลังโหลด (`isLoading`) ควรกำหนดค่าเริ่มต้นเป็น `true` ก่อนเรียกคำสั่ง `fetch()` เพื่อแสดงสัญลักษณ์ `ActivityIndicator` และปรับค่ากลับเป็น `false` เสมอภายในบล็อก `finally` เพื่อปิดสัญลักษณ์โหลดไม่ว่าการเชื่อมต่อจะสำเร็จหรือล้มเหลว
2) การจัดการสถานะข้อผิดพลาด (`error`) ควรใช้บล็อก `try-catch` ดักจับปัญหาการเชื่อมต่อเครือข่ายขัดข้อง และบันทึกข้อความแจ้งเตือนเพื่อแสดงผลคู่กับปุ่มสั่งลองเชื่อมต่อใหม่อีกครั้ง
3) การตรวจสอบความสำเร็จของคำขอผ่าน `response.ok` มีความจำเป็นอย่างยิ่ง เนื่องจากในกรณีที่เชื่อมต่อเครือข่ายสำเร็จแต่เซิร์ฟเวอร์ตอบกลับด้วยรหัสข้อผิดพลาด เช่น 404 หรือ 500 ฟังก์ชัน `fetch()` จะไม่โยนข้อผิดพลาดเข้าสู่บล็อก `catch` โดยอัตโนมัติ ผู้พัฒนาจึงต้องตรวจสอบค่า `response.ok` ซึ่งจะมีค่าเป็นจริงเฉพาะเมื่อรหัสสถานะ HTTP อยู่ในช่วง 200 ถึง 299 เท่านั้น

---

## 8.7 การประยุกต์ใช้ในการทำระบบจำเซสชันการล็อกอิน (Auth Token Caching)

หนึ่งในกรณีศึกษาการประยุกต์ใช้งาน AsyncStorage ที่พบได้แพร่หลายในแอปพลิเคชันเชิงพาณิชย์คือการจัดการเซสชันการเข้าสู่ระบบของผู้ใช้งาน เมื่อผู้ใช้ยืนยันตัวตนผ่าน API สำเร็จ แอปพลิเคชันจะจัดเก็บโทเค็นยืนยันตัวตน (Auth Token) ลงใน AsyncStorage เพื่อให้นำกลับมาตรวจสอบอัตโนมัติในการเปิดใช้งานครั้งถัดไปโดยที่ผู้ใช้ไม่ต้องกรอกรหัสผ่านซ้ำ

### ลำดับการทำงานของระบบจดจำสถานะการเข้าสู่ระบบ

กระบวนการทำงานเริ่มต้นทันทีเมื่อผู้ใช้เปิดแอปพลิเคชัน โดยระบบจะอ่านค่าโทเค็นจากพื้นที่จัดเก็บ `AsyncStorage` เป็นอันดับแรก ในกรณีที่ตรวจพบโทเค็นเดิมบันทึกอยู่ แอปพลิเคชันจะอนุญาตให้ข้ามไปยังหน้าจอหลักหรือหน้าแดชบอร์ดได้ทันที แต่หากไม่พบโทเค็นในหน่วยความจำ ระบบจะแสดงหน้าจอเข้าสู่ระบบเพื่อให้ผู้ใช้กรอกข้อมูลยืนยันตัวตนผ่าน API และเมื่อการตรวจสอบสิทธิ์สำเร็จจึงบันทึกโทเค็นชุดใหม่ลงใน `AsyncStorage` ก่อนนำทางเข้าสู่หน้าจอหลักต่อไป

โครงสร้างโค้ดต่อไปนี้แสดงตัวอย่างการตรวจสอบสิทธิ์จากหน่วยความจำเครื่องขณะเริ่มต้นเปิดแอปพลิเคชันควบคู่กับฟังก์ชันเข้าสู่ระบบและออกจากระบบ

```tsx
import { useEffect, useState } from 'react';
import { View, Text, Button, StyleSheet, ActivityIndicator } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';

export default function AppSessionManager() {
  const [appReady, setAppReady] = useState(false);
  const [userToken, setUserToken] = useState<string | null>(null);

  // ตรวจเช็คโทเค็นที่ถูกแคชไว้ตอนเปิดแอป
  useEffect(() => {
    const checkToken = async () => {
      try {
        const token = await AsyncStorage.getItem('user_auth_token');
        if (token) {
          setUserToken(token); // อัปเดตสเตตหากพบข้อมูลเก่า
        }
      } catch (e) {
        console.error(e);
      } finally {
        setAppReady(true);
      }
    };
    checkToken();
  }, []);

  // ฟังก์ชันจำลองล็อกอิน
  const handleLogin = async () => {
    const mockToken = 'jwt-secure-token-123456';
    await AsyncStorage.setItem('user_auth_token', mockToken);
    setUserToken(mockToken);
  };

  // ฟังก์ชันล็อกเอาต์
  const handleLogout = async () => {
    await AsyncStorage.removeItem('user_auth_token');
    setUserToken(null);
  };

  if (!appReady) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" />
      </View>
    );
  }

  return (
    <View style={styles.container}>
      {userToken ? (
        <View>
          <Text style={styles.text}>🔐 ยินดีต้อนรับกลับ! เข้าสู่ระบบสำเร็จ</Text>
          <Text style={styles.subText}>Token: {userToken}</Text>
          <Button title="ออกจากระบบ (Logout)" color="#ef4444" onPress={handleLogout} />
        </View>
      ) : (
        <View>
          <Text style={styles.text}>🔓 กรุณาลงชื่อเข้าใช้งาน</Text>
          <Button title="ลงชื่อเข้าใช้จำลอง (Login)" onPress={handleLogin} />
        </View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, justifyContent: 'center', alignItems: 'center', backgroundColor: '#f1f5f9' },
  center: { flex: 1, justifyContent: 'center', alignItems: 'center' },
  text: { fontSize: 18, fontWeight: 'bold', marginBottom: 10, textAlign: 'center' },
  subText: { fontSize: 13, color: '#64748b', marginBottom: 20, textAlign: 'center' },
});
```

## 8.8 สรุปท้ายบทเรียน

ไลบรารี AsyncStorage เป็นกลไกหลักสำหรับการรักษาความคงอยู่ของข้อมูลในระดับอุปกรณ์แบบคีย์และค่า (Key-Value) ที่ประมวลผลแบบไม่ประสานเวลาอยู่เบื้องหลังโดยไม่ขัดขวางการตอบสนองของส่วนติดต่อผู้ใช้ (React Native Async Storage, 2024) ข้อมูลที่จัดเก็บจะคงอยู่ถาวรจนกว่าจะถอนการติดตั้งหรือสั่งลบข้อมูล โดยทำงานผ่านคำสั่ง `async/await` ร่วมกับเมธอดพื้นฐาน ได้แก่ `setItem` สำหรับบันทึกข้อมูล `getItem` สำหรับอ่านข้อมูล และ `removeItem` สำหรับลบรายการที่ระบุคีย์ ทั้งนี้เนื่องจากระบบรองรับเฉพาะข้อความสตริง การจัดเก็บข้อมูลประเภทออบเจกต์หรืออาร์เรย์จึงต้องแปลงเป็นสตริงด้วย `JSON.stringify()` ก่อนบันทึก และแปลงกลับเป็นออบเจกต์ด้วย `JSON.parse()` เมื่อดึงข้อมูลขึ้นมาใช้งาน

สำหรับการสื่อสารข้อมูลกับเซิร์ฟเวอร์ภายนอกผ่านเครือข่าย แพลตฟอร์ม Expo รองรับการใช้งานฟังก์ชันมาตรฐาน `fetch()` (MDN Web Docs, 2024) ทั้งการดึงข้อมูลด้วย HTTP GET ร่วมกับ `useEffect` เพื่อแปลงผลลัพธ์ผ่านเมธอด `.json()` และการส่งข้อมูลใหม่ขึ้นสู่เซิร์ฟเวอร์ด้วย HTTP POST โดยกำหนด `method`, `headers` ชนิด JSON และ `body` ที่แปลงเป็นสตริงอย่างครบถ้วน นอกจากนี้ การพัฒนาแอปพลิเคชันที่มีความเสถียรจำเป็นต้องผสานการจัดการสถานะ `isLoading` คู่กับ `ActivityIndicator` การดักจับข้อผิดพลาดผ่านบล็อก `try-catch` และการตรวจสอบค่า `response.ok` เพื่อคัดกรองรหัสข้อผิดพลาดจากเซิร์ฟเวอร์ ตลอดจนสามารถบูรณาการร่วมกับ AsyncStorage เพื่อแคชโทเค็นการเข้าสู่ระบบและรองรับการทำงานแบบออฟไลน์ได้อย่างมีประสิทธิภาพ

---

## 8.9 แหล่งข้อมูลอ้างอิงและศึกษาเพิ่มเติม (References)

* Expo. (2024). *Using SQLite*. จาก https://docs.expo.dev/versions/v54.0.0/sdk/sqlite/
* MDN Web Docs. (2024). *Using the Fetch API*. จาก https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch
* React Native Async Storage. (2024). *Async Storage Documentation*. จาก https://react-native-async-storage.github.io/async-storage/docs/install/

---

← [ย้อนกลับแผนการสอน 01-lesson-plan.md](./01-lesson-plan.md) | [กลับหน้าสารบัญหลัก (Course Index)](../README.md) | [ทำแบบทดสอบถัดไป 03-quiz.md](./03-quiz.md) →
