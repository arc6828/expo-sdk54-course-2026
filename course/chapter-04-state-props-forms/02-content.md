# บทที่ 4 การจัดการสถานะ พร็อพส์ และแบบฟอร์มรับข้อมูล (Content)

การพัฒนาส่วนติดต่อผู้ใช้ของแอปพลิเคชันบนอุปกรณ์พกพาให้ตอบสนองต่อพฤติกรรมของผู้ใช้งานได้อย่างมีประสิทธิภาพ จำเป็นต้องอาศัยกลไกการจัดการข้อมูลที่เปลี่ยนแปลงตามเหตุการณ์ เช่น การป้อนข้อความหรือการส่งแบบฟอร์ม ในสถาปัตยกรรมของ React Native แนวคิดเรื่องสถานะภายใน (State) และคุณสมบัติภายนอก (Props) ทำหน้าที่ควบคุมกระแสข้อมูลและการเรนเดอร์หน้าจอใหม่โดยอัตโนมัติ บทเรียนนี้นำเสนอหลักการใช้งาน useState Hook การพัฒนาแบบฟอร์มแบบ Controlled Components การยกสถานะขึ้น (Lifting State Up) และการตรวจสอบความถูกต้องของข้อมูล

---

## 4.1 แนวคิดของสถานะ (State) ใน React Native และการใช้งาน useState Hook

### 1) ความหมายและหลักการทำงานของ State
สถานะ หรือ **State** คือข้อมูลภายในคอมโพเนนต์ (React, 2024) ที่สามารถเปลี่ยนแปลงค่าได้ตลอดเวลา (Mutable) ในแต่ละรอบอายุการทำงาน (Lifecycle) ของคอมโพเนนต์ เมื่อค่าของ State ถูกแก้ไขด้วยฟังก์ชันเฉพาะตัว ระบบของ React จะทำการวาดคอมโพเนนต์ชิ้นนั้นใหม่บนหน้าจอ (Re-render) ทันที เพื่อสะท้อนการเปลี่ยนแปลงของข้อมูลล่าสุดให้ปรากฏแก่ผู้ใช้งานอย่างถูกต้อง

### 2) การเรียกใช้งาน useState Hook
ในการพัฒนาด้วย Functional Components ผู้พัฒนาสามารถประกาศตัวแปรสถานะเริ่มต้นและฟังก์ชันสำหรับการเปลี่ยนแปลงค่าสถานะผ่าน `useState` Hook (React, 2024) ดังแสดงในตัวอย่างโค้ดต่อไปนี้

```tsx
import { useState } from 'react';
import { View, Text, Button, StyleSheet } from 'react-native';

export default function CounterApp() {
  // ประกาศ State ชื่อ count มีค่าเริ่มต้นเป็น 0 และมีฟังก์ชัน setCount ในการแก้ไขค่า
  const [count, setCount] = useState<number>(0);

  return (
    <View style={styles.container}>
      <Text style={styles.text}>จำนวนคลิกปัจจุบัน: {count}</Text>
      {/* เมื่อคลิกปุ่ม ให้เพิ่มค่า count ขึ้นทีละ 1 */}
      <Button title="กดเพิ่มจำนวน" onPress={() => setCount(count + 1)} />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  text: {
    fontSize: 20,
    marginBottom: 20,
  },
});
```

---

## 4.2 ข้อแตกต่างและการทำงานร่วมกันระหว่าง State และ Props

การทำความเข้าใจข้อแตกต่างระหว่าง State และ Props ถือเป็นรากฐานสำคัญของการออกแบบสถาปัตยกรรมข้อมูลใน React Native ซึ่งสามารถจำแนกคุณลักษณะสำคัญของกลไกทั้งสองส่วนได้ดังตารางเปรียบเทียบต่อไปนี้

| คุณลักษณะ | State (สถานะภายใน) | Props (คุณสมบัติภายนอก) |
| --- | --- | --- |
| **ที่มา (Source)** | กำหนดและสร้างขึ้นภายในคอมโพเนนต์ตัวเอง | ส่งผ่านมาจากคอมโพเนนต์แม่ (Parent) |
| **การแก้ไขค่า (Mutability)** | เปลี่ยนแปลงได้อิสระโดยเรียกใช้ฟังก์ชัน Setter (เช่น `setCount`) | เปลี่ยนแปลงค่าไม่ได้จากภายในลูก (ใช้อ่านอย่างเดียว - Read-Only) |
| **ตัวเหนี่ยวนำให้เกิดการวาดหน้าจอใหม่ (Re-render Trigger)** | ส่งผลให้เรนเดอร์ใหม่ทันทีเมื่อเรียกฟังก์ชันอัปเดตค่า | ส่งผลให้คอมโพเนนต์ลูกเรนเดอร์ใหม่ทันทีเมื่อแม่เปลี่ยนค่า Props |
| **บทบาทหน้าที่หลัก** | เก็บข้อมูลประวัติย่อย ความชอบ หรืออินพุตที่ผู้ใช้กำลังพิมพ์ | ส่งผ่านการตั้งค่า หน้าตา หรือสั่งทำเหตุการณ์กลับไปหาแม่ |

---

## 4.3 การทำแบบฟอร์มด้วย Controlled Components ผ่าน TextInput

ในการพัฒนาเว็บหรือแอปพลิเคชันแบบดั้งเดิม ค่าข้อความที่ถูกป้อนมักจัดเก็บอยู่ภายในระบบแป้นพิมพ์หรือโครงสร้าง DOM โดยตรง แต่ใน React Native การพัฒนาแบบฟอร์มที่มีความแม่นยำและเป็นระเบียบจะยึดแนวคิด **Controlled Components** (React Native, 2024) ซึ่งหมายถึงการนำ State ของ React มาทำหน้าที่เป็นแหล่งข้อมูลที่ถูกต้องเพียงหนึ่งเดียว (Single Source of Truth) สำหรับควบคุมค่าของคอมโพเนนต์รับข้อมูลชิ้นนั้น

### 1) วิธีการสร้าง Controlled Input
ผู้พัฒนาต้องประกาศตัวแปร State สำหรับบันทึกข้อความ และผูกพร็อพส์ `value` ของ `TextInput` เข้ากับตัวแปรสถานะดังกล่าว พร้อมกำหนดเหตุการณ์ `onChangeText` ให้นำข้อความสตริงล่าสุดที่ผู้ใช้ป้อนไปอัปเดตค่าในตัวแปรสถานะทันที

```tsx
import { useState } from 'react';
import { View, TextInput, Text, StyleSheet } from 'react-native';

export default function ControlledInput() {
  const [username, setUsername] = useState<string>('');

  return (
    <View style={styles.container}>
      <TextInput
        style={styles.input}
        value={username}
        onChangeText={setUsername} // มีค่าเท่ากับ (text) => setUsername(text)
        placeholder="กรอกชื่อผู้ใช้ของคุณ..."
      />
      <Text style={styles.previewText}>ค่าสเตตปัจจุบัน: {username}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    padding: 20,
  },
  input: {
    borderWidth: 1,
    borderColor: '#94a3b8',
    borderRadius: 8,
    padding: 12,
    fontSize: 16,
  },
  previewText: {
    marginTop: 10,
    color: '#64748b',
  },
});
```

---

## 4.4 การแบ่งปันข้อมูลย้อนกลับด้วยหลักการ Lifting State Up

กระแสข้อมูลใน React ไหลเวียนไปในทิศทางเดียวจากบนลงล่าง (Parent to Child) หากระบบต้องการให้คอมโพเนนต์ลูกหลายชิ้นใช้งานสถานะร่วมกัน หรือต้องการส่งค่าที่รับจากช่องป้อนข้อมูลในคอมโพเนนต์ลูกกลับขึ้นไปปรับเปลี่ยนสถานะที่คอมโพเนนต์แม่ ผู้พัฒนาจำเป็นต้องประยุกต์ใช้หลักการยกสถานะขึ้น หรือ **Lifting State Up**

### แนวปฏิบัติของการยกสถานะขึ้น (Lifting State Up)
1) ย้ายตำแหน่งจัดเก็บตัวแปร State ขึ้นไปประกาศไว้ในคอมโพเนนต์ที่เป็นบรรพบุรุษร่วมที่ใกล้ที่สุด (Common Ancestor) ของคอมโพเนนต์ลูกที่เกี่ยวข้อง
2) คอมโพเนนต์แม่สร้างฟังก์ชันสำหรับการประมวลผลและอัปเดตสถานะ จากนั้นส่งต่อฟังก์ชันดังกล่าวลงไปยังคอมโพเนนต์ลูกผ่านทาง Props
3) เมื่อเกิดเหตุการณ์การสัมผัสหรือการพิมพ์รับข้อความภายในคอมโพเนนต์ลูก คอมโพเนนต์ลูกจะเรียกใช้ฟังก์ชัน Callback ที่ได้รับทาง Props เพื่อส่งข้อมูลย้อนกลับขึ้นไปอัปเดตค่าสถานะบนคอมโพเนนต์แม่

```tsx
// 1. ชิ้นส่วนลูก (Child) - ช่องป้อนข้อมูล
interface SearchInputProps {
  query: string;
  onQueryChange: (text: string) => void;
}

function SearchInput({ query, onQueryChange }: SearchInputProps) {
  return (
    <TextInput
      value={query}
      onChangeText={onQueryChange} // กระตุ้น Callback ส่งค่ากลับขึ้นด้านบน
      placeholder="พิมพ์ค้นหาชื่อสินค้า..."
      style={{ borderWidth: 1, padding: 8, borderRadius: 6 }}
    />
  );
}

// 2. ชิ้นส่วนแม่ (Parent) - เก็บสเตตหลัก
import { useState } from 'react';
import { View, Text } from 'react-native';

export default function ProductCatalog() {
  const [searchQuery, setSearchQuery] = useState<string>('');

  return (
    <View style={{ padding: 20 }}>
      <Text style={{ fontSize: 18, marginBottom: 8 }}>แคตตาล็อกสินค้า</Text>
      {/* ส่งผ่านทั้งค่าสเตตและฟังก์ชันอัปเดตสเตตไปให้คอมโพเนนต์ลูก */}
      <SearchInput query={searchQuery} onQueryChange={setSearchQuery} />
      <Text style={{ marginTop: 10 }}>คุณกำลังค้นหาคำว่า: {searchQuery}</Text>
    </View>
  );
}
```

---

## 4.5 การจัดทำฟอร์มคำนวณค่าดัชนีมวลกาย (BMI Calculation Form)

นอกเหนือจากการรับและจัดเก็บข้อความทั่วไปแล้ว แบบฟอร์มในโมบายแอปพลิเคชันยังถูกนำไปประยุกต์ใช้ในการคำนวณทางคณิตศาสตร์จากตัวเลขที่ผู้ใช้งานป้อนเข้ามา เช่น การคำนวณยอดรวมราคาสินค้า หรือการประเมินดัชนีสุขภาพ เนื่องจากข้อมูลที่ได้รับจากคอมโพเนนต์ `TextInput` จะมีชนิดข้อมูลเป็นข้อความสตริง (`string`) เสมอ ผู้พัฒนาจึงต้องแปลงชนิดข้อมูลให้เป็นตัวเลขก่อนเริ่มกระบวนการคำนวณเพื่อป้องกันข้อผิดพลาดเชิงตรรกะ (`NaN`)

### 1) วิธีการผูกและแปลงค่าตัวเลข (Numeric Binding and Parsing)
การจัดการข้อมูลตัวเลขจากแบบฟอร์มอย่างรัดกุมเริ่มต้นจากการกำหนดพร็อพส์ `keyboardType="numeric"` บนคอมโพเนนต์ `TextInput` เพื่อบังคับให้อุปกรณ์เปิดแป้นพิมพ์ตัวเลขที่สะดวกต่อการป้อนค่า จากนั้นจึงนำข้อความที่จัดเก็บอยู่ในสถานะมาแปลงเป็นค่าตัวเลขทศนิยมหรือจำนวนเต็มด้วยฟังก์ชันมาตรฐานของภาษา JavaScript ได้แก่ `parseFloat()` หรือ `parseInt()` ควบคู่ไปกับแนวทางการเขียนโปรแกรมเชิงป้องกัน (Defensive Programming) โดยตรวจสอบเงื่อนไขว่าข้อมูลที่รับเข้ามาต้องไม่เป็นข้อความว่างเปล่าและตัวหารต้องมีค่ามากกว่าศูนย์เสมอเพื่อหลีกเลี่ยงปัญหาการหารด้วยศูนย์ (Division by Zero) ก่อนทำการคำนวณผลลัพธ์จริง

### 2) โค้ดตัวอย่างคอมโพเนนต์เครื่องคำนวณดัชนีมวลกาย (BMI Calculator)

```tsx
import { useState } from 'react';
import { View, Text, TextInput, Pressable, StyleSheet } from 'react-native';

export default function BMICalculator() {
  const [weight, setWeight] = useState<string>(''); // เก็บน้ำหนัก (กิโลกรัม) เป็นข้อความ
  const [height, setHeight] = useState<string>(''); // เก็บส่วนสูง (เซนติเมตร) เป็นข้อความ
  const [bmi, setBmi] = useState<number | null>(null); // เก็บคะแนน BMI คำนวณเสร็จ
  const [category, setCategory] = useState<string>(''); // เก็บเกณฑ์สุขภาพ

  const handleCalculate = () => {
    const w = parseFloat(weight);
    const h = parseFloat(height) / 100; // แปลงหน่วยเซนติเมตรเป็นเมตร

    if (w > 0 && h > 0) {
      const calculatedBmi = w / (h * h);
      setBmi(calculatedBmi);

      // แปลผลเกณฑ์ BMI (อ้างอิงตามเกณฑ์เอเชียแปซิฟิก)
      if (calculatedBmi < 18.5) {
        setCategory('น้ำหนักน้อยกว่าเกณฑ์ (ผอม)');
      } else if (calculatedBmi < 23) {
        setCategory('น้ำหนักปกติ (สุขภาพดี)');
      } else if (calculatedBmi < 25) {
        setCategory('น้ำหนักเกิน (ท้วม)');
      } else {
        setCategory('ภาวะอ้วน (Obese)');
      }
    } else {
      setBmi(null);
      setCategory('กรุณากรอกข้อมูลส่วนสูงและน้ำหนักให้ครบถ้วนถูกต้อง');
    }
  };

  return (
    <View style={styles.card}>
      <Text style={styles.cardTitle}>เครื่องคำนวณหาค่า BMI</Text>

      {/* ช่องกรอกน้ำหนัก */}
      <Text style={styles.label}>น้ำหนักตัว (กิโลกรัม)</Text>
      <TextInput
        style={styles.input}
        placeholder="ตัวอย่าง 65"
        placeholderTextColor="#64748b"
        keyboardType="numeric"
        value={weight}
        onChangeText={setWeight}
      />

      {/* ช่องกรอกส่วนสูง */}
      <Text style={styles.label}>ส่วนสูง (เซนติเมตร)</Text>
      <TextInput
        style={styles.input}
        placeholder="ตัวอย่าง 170"
        placeholderTextColor="#64748b"
        keyboardType="numeric"
        value={height}
        onChangeText={setHeight}
      />

      {/* ปุ่มสั่งคำนวณจัดด้วย Pressable */}
      <Pressable 
        onPress={handleCalculate} 
        style={({ pressed }) => [
          styles.button, 
          pressed ? styles.buttonPressed : null
        ]}
      >
        <Text style={styles.buttonText}>ประมวลผลดัชนีมวลกาย</Text>
      </Pressable>

      {/* พื้นที่แสดงผลการคำนวณแบบมีเงื่อนไข (Conditional Rendering) */}
      {bmi !== null && (
        <View style={styles.resultBox}>
          <Text style={styles.resultBmiText}>ค่า BMI ของคุณ: {bmi.toFixed(1)}</Text>
          <Text style={styles.resultCatText}>เกณฑ์ของคุณ: {category}</Text>
        </View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: '#1e293b',
    padding: 16,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: '#334155',
    marginVertical: 16,
  },
  cardTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#ffffff',
    marginBottom: 12,
  },
  label: {
    color: '#cbd5e1',
    fontSize: 13,
    marginBottom: 6,
  },
  input: {
    backgroundColor: '#0f172a',
    borderWidth: 1,
    borderColor: '#334155',
    borderRadius: 8,
    height: 44,
    paddingHorizontal: 12,
    color: '#ffffff',
    marginBottom: 12,
  },
  button: {
    backgroundColor: '#10b981', // สีเขียวนีออนสำหรับคำนวณสุขภาพ
    height: 44,
    borderRadius: 8,
    justifyContent: 'center',
    alignItems: 'center',
  },
  buttonPressed: {
    backgroundColor: '#059669',
  },
  buttonText: {
    color: '#ffffff',
    fontWeight: 'bold',
  },
  resultBox: {
    marginTop: 16,
    padding: 12,
    backgroundColor: '#0f172a',
    borderRadius: 8,
    alignItems: 'center',
  },
  resultBmiText: {
    color: '#ffffff',
    fontSize: 16,
    fontWeight: 'bold',
  },
  resultCatText: {
    color: '#38bdf8',
    fontSize: 14,
    marginTop: 4,
  },
});
```

---

## 4.6 การตรวจสอบความถูกต้องของฟอร์ม (Form Validation) และการแจ้งเตือนข้อผิดพลาด (Error Feedback)

แอปพลิเคชันที่มีมาตรฐานทางวิศวกรรมซอฟต์แวร์ต้องมีกระบวนการป้องกันไม่ให้ข้อมูลที่ผิดรูปแบบถูกส่งไปยังเซิร์ฟเวอร์ โดยระบบควรดำเนินการตรวจสอบความถูกต้องของข้อมูล (Validation) ทันทีในฝั่งอุปกรณ์ผู้ใช้งาน (Client-side) พร้อมแสดงข้อความชี้แนะข้อผิดพลาดอย่างชัดเจน

### 1) วิธีตรวจสอบข้อมูลแบบเรียลไทม์ (Real-time Validation)
ผู้พัฒนาสามารถเขียนฟังก์ชันตรวจสอบค่าของตัวแปรสถานะในทุกจังหวะการพิมพ์ และบันทึกข้อความแจ้งเตือนลงในตัวแปรสถานะสำหรับเก็บข้อผิดพลาด หรือคำนวณเงื่อนไขความถูกต้องจากสถานะปัจจุบันได้โดยตรง ดังตัวอย่างฟังก์ชันตรวจสอบรูปแบบอีเมลต่อไปนี้

```tsx
// ตรวจสอบว่ารูปแบบอีเมลถูกต้องหรือไม่โดยใช้ Regular Expression (Regex)
const validateEmail = (emailText: string) => {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  if (!emailRegex.test(emailText)) {
    return 'รูปแบบอีเมลไม่ถูกต้อง';
  }
  return '';
};
```

### 2) การจัดการสถานะปุ่มกดสัมผัสและการแสดงผลข้อผิดพลาด
การออกแบบส่วนติดต่อผู้ใช้เพื่อแจ้งเตือนข้อผิดพลาดอย่างมีประสิทธิภาพทำได้โดยการเปลี่ยนสีเส้นขอบของกล่อง `TextInput` ให้เป็นสีส้มหรือสีแดงทันทีเมื่อตัวแปรสถานะข้อผิดพลาดมีข้อความแจ้งเตือนปรากฏอยู่ ควบคู่ไปกับการนำตัวแปรตรรกะที่ประเมินความสมบูรณ์ของแบบฟอร์มโดยรวม เช่น `isFormValid` ไปผูกกับพร็อพส์ `disabled` ของคอมโพเนนต์ `Pressable` เพื่อระงับการกดส่งข้อมูลชั่วคราวและปรับลดความทึบแสงของปุ่มให้ดูจางลงตราบใดที่ผู้ใช้งานยังกรอกข้อมูลไม่ครบถ้วนตามเงื่อนไขที่กำหนด

---

## 4.7 โค้ดตัวอย่างการประกอบฟอร์มลงทะเบียนพร้อมระบบตรวจสอบแบบเรียลไทม์

โค้ดตัวอย่างด้านล่างนี้แสดงวิธีการบูรณาการสถานะของช่องรับข้อมูลหลายช่อง การตรวจสอบความถูกต้องของอีเมลและรหัสผ่านแบบเรียลไทม์ ตลอดจนการควบคุมสถานะของปุ่มสัมผัสให้เปิดใช้งานเฉพาะเมื่อข้อมูลผ่านเกณฑ์ครบถ้วน

```tsx
import { useState } from 'react';
import { 
  StyleSheet, 
  Text, 
  View, 
  TextInput, 
  Pressable, 
  SafeAreaView, 
  Alert 
} from 'react-native';

export default function RegisterForm() {
  // 1. ประกาศตัวแปรสำหรับผูกฟอร์มรับอินพุต
  const [email, setEmail] = useState<string>('');
  const [password, setPassword] = useState<string>('');
  
  // 2. ประกาศตัวแปรเก็บสถานะขอบบกพร่อง
  const [emailError, setEmailError] = useState<string>('');
  const [passwordError, setPasswordError] = useState<string>('');

  // 3. ฟังก์ชันดักจับความถูกต้องของอีเมล
  const handleEmailChange = (text: string) => {
    setEmail(text);
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (text.trim() === '') {
      setEmailError('กรุณากรอกอีเมลของคุณ');
    } else if (!emailRegex.test(text)) {
      setEmailError('อีเมลต้องเป็นรูปแบบที่ถูกต้อง เช่น name@domain.com');
    } else {
      setEmailError('');
    }
  };

  // 4. ฟังก์ชันดักจับความยาวรหัสผ่าน
  const handlePasswordChange = (text: string) => {
    setPassword(text);
    if (text.trim() === '') {
      setPasswordError('กรุณากรอกรหัสผ่าน');
    } else if (text.length < 6) {
      setPasswordError('รหัสผ่านต้องมีความยาวอย่างน้อย 6 ตัวอักษร');
    } else {
      setPasswordError('');
    }
  };

  // 5. ประเมินสัญญานว่าฟอร์มโดยรวมสมบูรณ์พร้อมส่งหรือไม่
  const isFormValid = 
    email.trim() !== '' && 
    password.trim() !== '' && 
    emailError === '' && 
    passwordError === '';

  const handleSubmit = () => {
    if (isFormValid) {
      Alert.alert('ลงทะเบียนสำเร็จ', `อีเมล: ${email}\nรหัสผ่านของคุณปลอดภัยเรียบร้อย`);
    }
  };

  return (
    <SafeAreaView style={styles.safeArea}>
      <View style={styles.container}>
        <Text style={styles.title}>สร้างบัญชีสมาชิก</Text>
        
        {/* ฟอร์มรับอีเมล */}
        <View style={styles.inputGroup}>
          <Text style={styles.label}>ที่อยู่อีเมล</Text>
          <TextInput
            style={[
              styles.input, 
              emailError ? styles.inputInvalid : null
            ]}
            placeholder="ตัวอย่าง user@email.com"
            placeholderTextColor="#64748b"
            value={email}
            onChangeText={handleEmailChange}
            keyboardType="email-address"
            autoCapitalize="none"
          />
          {emailError ? <Text style={styles.errorText}>{emailError}</Text> : null}
        </View>

        {/* ฟอร์มรับรหัสผ่าน */}
        <View style={styles.inputGroup}>
          <Text style={styles.label}>รหัสผ่าน (Password)</Text>
          <TextInput
            style={[
              styles.input, 
              passwordError ? styles.inputInvalid : null
            ]}
            placeholder="ตั้งรหัสผ่านอย่างน้อย 6 ตัว"
            placeholderTextColor="#64748b"
            value={password}
            onChangeText={handlePasswordChange}
            secureTextEntry={true}
            autoCapitalize="none"
          />
          {passwordError ? <Text style={styles.errorText}>{passwordError}</Text> : null}
        </View>

        {/* ปุ่มบันทึกข้อมูลโต้ตอบตามความถูกต้องของข้อมูล */}
        <Pressable
          disabled={!isFormValid} // ล็อกไม่ให้คลิกปุ่มหากฟอร์มไม่สมบูรณ์
          onPress={handleSubmit}
          style={({ pressed }) => [
            styles.submitButton,
            !isFormValid ? styles.submitButtonDisabled : null,
            pressed && isFormValid ? styles.submitButtonPressed : null
          ]}
        >
          <Text style={styles.submitButtonText}>ลงทะเบียนบัญชีใหม่</Text>
        </Pressable>

      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safeArea: {
    flex: 1,
    backgroundColor: '#0f172a',
    justifyContent: 'center',
  },
  container: {
    padding: 24,
    marginHorizontal: 16,
    backgroundColor: '#1e293b',
    borderRadius: 16,
    borderWidth: 1,
    borderColor: '#334155',
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#ffffff',
    textAlign: 'center',
    marginBottom: 24,
  },
  inputGroup: {
    marginBottom: 16,
  },
  label: {
    fontSize: 14,
    color: '#cbd5e1',
    marginBottom: 6,
    fontWeight: '500',
  },
  input: {
    height: 48,
    backgroundColor: '#0f172a',
    borderWidth: 1,
    borderColor: '#334155',
    borderRadius: 8,
    paddingHorizontal: 12,
    color: '#ffffff',
    fontSize: 15,
  },
  inputInvalid: {
    borderColor: '#f43f5e', // เปลี่ยนกรอบเป็นสีส้มแดงเตือนภัย
  },
  errorText: {
    fontSize: 12,
    color: '#f43f5e',
    marginTop: 6,
  },
  submitButton: {
    backgroundColor: '#3b82f6',
    height: 48,
    borderRadius: 8,
    justifyContent: 'center',
    alignItems: 'center',
    marginTop: 10,
  },
  submitButtonDisabled: {
    backgroundColor: '#1e293b',
    borderColor: '#334155',
    borderWidth: 1,
    opacity: 0.5,
  },
  submitButtonPressed: {
    backgroundColor: '#2563eb',
  },
  submitButtonText: {
    color: '#ffffff',
    fontSize: 16,
    fontWeight: 'bold',
  },
});
```

---

## สรุปท้ายบทเรียน

สถานะ (State) เป็นหน่วยความจำภายในคอมโพเนนต์ที่สามารถเปลี่ยนแปลงค่าได้ผ่านฟังก์ชันอัปเดตของ `useState` Hook ซึ่งจะกระตุ้นให้ React วาดส่วนติดต่อผู้ใช้บนหน้าจอใหม่โดยอัตโนมัติ ในขณะที่พร็อพส์ (Props) เป็นคุณสมบัติภายนอกที่ส่งผ่านจากคอมโพเนนต์แม่ลงมายังคอมโพเนนต์ลูกในลักษณะอ่านได้อย่างเดียว (Read-Only) การทำงานประสานกันระหว่างกลไกทั้งสองช่วยให้การจัดการกระแสข้อมูลแบบทิศทางเดียวมีความชัดเจนและตรวจสอบได้ง่าย เมื่อต้องการแบ่งปันข้อมูลร่วมกันหรือส่งค่าจากคอมโพเนนต์ลูกย้อนกลับขึ้นไปยังคอมโพเนนต์แม่ ผู้พัฒนาสามารถประยุกต์ใช้หลักการยกสถานะขึ้น (Lifting State Up) โดยจัดเก็บสถานะหลักไว้ที่บรรพบุรุษร่วมแล้วส่งฟังก์ชัน Callback ผ่านทาง Props ลงมาให้คอมโพเนนต์ลูกเรียกใช้งาน

สำหรับการพัฒนาแบบฟอร์มรับข้อมูลใน React Native มาตรฐานสำคัญคือการออกแบบในรูปแบบ Controlled Components ที่ผูกตัวแปรสถานะเข้ากับพร็อพส์ `value` และรับค่าการเปลี่ยนแปลงผ่านเหตุการณ์ `onChangeText` ของ `TextInput` เพื่อให้สถานะเป็นแหล่งข้อมูลที่ถูกต้องเพียงหนึ่งเดียว ในกรณีที่แบบฟอร์มเกี่ยวข้องกับการคำนวณเชิงตัวเลข เช่น การคำนวณดัชนีมวลกาย ผู้พัฒนาจำเป็นต้องแปลงข้อความสตริงให้เป็นชนิดข้อมูลตัวเลขด้วย `parseFloat()` พร้อมตรวจสอบค่าว่างและค่าศูนย์ก่อนประมวลผล นอกจากนี้ การตรวจสอบความถูกต้องของข้อมูลในฝั่งไคลเอนต์แบบเรียลไทม์ควบคู่กับการแสดงข้อความแจ้งเตือนข้อผิดพลาดและการกำหนดพร็อพส์ `disabled` บนปุ่ม `Pressable` ช่วยยกระดับความมั่นคงปลอดภัยและประสบการณ์การใช้งานของแอปพลิเคชันได้อย่างสมบูรณ์

---

## แหล่งข้อมูลอ้างอิง

* React. (2024). *State: A Component's Memory*. จาก https://react.dev/learn/state-a-components-memory
* React. (2024). *Synchronizing with Effects*. จาก https://react.dev/learn/synchronizing-with-effects
* React Native. (2024). *Handling Text Input*. จาก https://reactnative.dev/docs/handling-text-input

---

← [ย้อนกลับแผนการสอน 01-lesson-plan.md](./01-lesson-plan.md) | [กลับหน้าสารบัญหลัก (Course Index)](../README.md) | [ทำแบบทดสอบถัดไป 03-quiz.md](./03-quiz.md) →
