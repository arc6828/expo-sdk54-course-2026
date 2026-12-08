# ปฏิบัติการบทที่ 8 การสร้างแอปบันทึกข้อคิดเห็นออนไลน์แบบจดจำประวัติ (Lab)

ปฏิบัติการนี้มุ่งฝึกทักษะการบูรณาการหน่วยความจำถาวรภายในเครื่องร่วมกับการรับส่งข้อมูลผ่านเครือข่าย โดยผู้เรียนจะได้พัฒนาแอปพลิเคชันสมุดโน้ตบันทึกและซิงก์ความคิดเห็นออนไลน์ (Synchronized Note Keeper) ซึ่งทำหน้าที่ดึงรายการบันทึกจาก REST API ด้วยคำสั่ง HTTP GET มาแสดงผลในรายการ เปิดแบบฟอร์มรับข้อมูลเพื่อส่งโน้ตใหม่ขึ้นเซิร์ฟเวอร์ด้วย HTTP POST และสำรองข้อมูลล่าสุดลงในตัวเครื่องผ่าน `AsyncStorage` เพื่อให้สามารถแสดงประวัติบันทึกเดิมได้อย่างต่อเนื่องแม้ในสภาวะที่สัญญาณอินเทอร์เน็ตขัดข้อง

---

## 1) วัตถุประสงค์การเรียนรู้
1.1) สามารถติดตั้งและเขียนโปรแกรมสำรองข้อมูลแบบออฟไลน์แคชชิ่ง (Offline-First Caching) โดยอ่านประวัติข้อมูลจาก `AsyncStorage` ขึ้นมาแสดงผลเมื่อเครือข่ายขัดข้อง
1.2) สามารถเขียนระบบส่งข้อมูลด้วย Fetch API ในรูปแบบ HTTP POST เพื่อสร้างรายการบันทึกใหม่บนเซิร์ฟเวอร์ภายนอกได้สำเร็จ
1.3) สามารถจัดการสถานะระหว่างรอโหลดข้อมูล (Loading) และแสดงกล่องแจ้งเตือน `Alert` เมื่อการเชื่อมต่อเครือข่ายล้มเหลวได้อย่างเหมาะสม
1.4) สามารถแปลงอาร์เรย์ของข้อมูลโพสต์ให้เป็นสตริง JSON เพื่อจัดเก็บและแปลงกลับคืนเพื่อแสดงผลร่วมกับคอมโพเนนต์ `FlatList` ได้อย่างถูกต้อง

---

## 2) โจทย์และข้อกำหนดปฏิบัติการ (Requirements)

ผู้เรียนต้องพัฒนาแอปพลิเคชันให้มีโครงสร้างองค์ประกอบและกลไกการทำงานครบถ้วนตามข้อกำหนดต่อไปนี้

2.1) การดึงข้อมูลเริ่มต้นและการสำรองแคช เมื่อเปิดแอปพลิเคชันครั้งแรกให้ส่งคำขอ HTTP GET ไปยังจุดปลายทางต่อไปนี้เพื่อดึงรายการบันทึกจำนวน 5 รายการล่าสุดมาแสดงผล และเมื่อได้รับข้อมูลสำเร็จต้องบันทึกอาร์เรย์ดังกล่าวลงใน `AsyncStorage` ภายใต้คีย์ `'cached_notes'` เสมอ

```http
GET https://jsonplaceholder.typicode.com/posts?_limit=5
```

2.2) การส่งข้อมูลบันทึกใหม่ กำหนดให้มีแบบฟอร์มรับค่าหัวข้อโน้ต (Title) และรายละเอียดเนื้อหา (Content) เมื่อผู้ใช้กดปุ่มยืนยันให้ส่งคำขอ HTTP POST ไปยังจุดปลายทางต่อไปนี้ และเมื่อได้รับผลลัพธ์ตอบกลับสำเร็จให้นำรายการใหม่ไปแทรกไว้ลำดับบนสุดของรายการบนหน้าจอพร้อมอัปเดตข้อมูลแคชในเครื่องทันที

```http
POST https://jsonplaceholder.typicode.com/posts
```

2.3) ระบบรองรับสภาวะออฟไลน์ ในกรณีที่อุปกรณ์ไม่มีสัญญาณอินเทอร์เน็ตหรือเซิร์ฟเวอร์ปลายทางไม่ตอบสนองจนคำสั่ง `fetch()` ล้มเหลว แอปพลิเคชันต้องไม่หยุดทำงานผิดปกติ แต่ต้องดึงข้อมูลที่สำรองไว้ล่าสุดจาก `AsyncStorage` ขึ้นมาแสดงบนรายการแทน พร้อมแสดงกล่องแจ้งเตือนผ่าน `Alert.alert` เพื่อแจ้งให้ผู้ใช้ทราบว่ากำลังแสดงข้อมูลจากหน่วยความจำเครื่อง

2.4) การออกแบบส่วนติดต่อผู้ใช้ กำหนดให้จัดโครงสร้างหน้าจอด้วยโทนสีเข้มที่อ่านง่าย แยกช่องกรอกหัวข้อและเนื้อหาออกจากกันอย่างชัดเจน แสดงสัญลักษณ์หมุนโหลด `ActivityIndicator` ระหว่างสื่อสารผ่านเครือข่าย และแสดงรายการบันทึกแต่ละชิ้นในรูปแบบการ์ดผ่าน `FlatList`

---

## 3) ขั้นตอนการลงมือปฏิบัติ (Step-by-Step Tutorial)

### ขั้นตอนที่ 1 ติดตั้งแพ็กเกจเสริมสำหรับเก็บข้อมูลถาวร

1) เปิดเทอร์มินัลในโฟลเดอร์โครงการและรันคำสั่งติดตั้งไลบรารีสำหรับจัดการหน่วยเก็บข้อมูลถาวรภายในตัวเครื่อง

```bash
npx expo install @react-native-async-storage/async-storage
```

### ขั้นตอนที่ 2 สร้างฟังก์ชันตัวช่วยสำหรับอ่านและเขียนข้อมูลแคช

1) เขียนฟังก์ชันแยกส่วนสำหรับการแปลงอาร์เรย์เป็นสตริง JSON เพื่อบันทึกลงเครื่อง และการอ่านสตริงกลับมาแปลงเป็นอาร์เรย์ต้นฉบับพร้อมดักจับข้อผิดพลาด

```tsx
import AsyncStorage from '@react-native-async-storage/async-storage';

const CACHE_KEY = 'cached_notes';

// บันทึกอาร์เรย์ของโพสต์ลงเครื่อง
const cacheNotes = async (notes: any[]) => {
  try {
    await AsyncStorage.setItem(CACHE_KEY, JSON.stringify(notes));
  } catch (e) {
    console.error('ไม่สามารถแคชข้อมูลได้:', e);
  }
};

// กู้ประวัติอาร์เรย์จากเครื่อง
const getCachedNotes = async () => {
  try {
    const raw = await AsyncStorage.getItem(CACHE_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch (e) {
    console.error('ไม่สามารถดึงข้อมูลแคชได้:', e);
    return [];
  }
};
```

### ขั้นตอนที่ 3 จัดการสถานะการดึงข้อมูลและกู้คืนข้อมูลออฟไลน์

1) ประกาศตัวแปรสถานะ `notes` สำหรับเก็บรายการโพสต์ `isLoading` สำหรับสถานะการดึงข้อมูล และ `isSubmitting` สำหรับสถานะการส่งฟอร์ม
2) เขียนฟังก์ชันดึงข้อมูลเริ่มต้นที่ตรวจสอบค่า `response.ok` ก่อนบันทึกแคช และสลับไปเรียกใช้ข้อมูลจาก `getCachedNotes()` ทันทีภายในบล็อก `catch` เมื่อเครือข่ายขัดข้อง

```tsx
const loadInitialData = async () => {
  try {
    setIsLoading(true);
    const response = await fetch('https://jsonplaceholder.typicode.com/posts?_limit=5');
    
    if (response.ok) {
      const data = await response.json();
      setNotes(data);
      await cacheNotes(data); // บันทึกสำรองลง Storage
    } else {
      throw new Error('การตอบรับจากเซิร์ฟเวอร์ไม่สมบูรณ์');
    }
  } catch (error) {
    // กรณีเน็ตหลุด ให้กู้ข้อมูลเก่าขึ้นมาโชว์ตัว
    const localData = await getCachedNotes();
    setNotes(localData);
    Alert.alert('โหมดออฟไลน์', 'ไม่สามารถเชื่อมต่อเซิร์ฟเวอร์ได้ ดึงข้อมูลล่าสุดที่บันทึกไว้ในเครื่องขึ้นมาแสดงผลแทน');
  } finally {
    setIsLoading(false);
  }
};
```

---

## 4. โค้ดเฉลยฉบับสมบูรณ์ (Complete Solution)

ผู้เรียนสามารถคัดลอกซอร์สโค้ดของแอปพลิเคชันแบบหน้าต่างเดียวชุดนี้ ไปจัดทำและบันทึกทับในไฟล์หลักของโครงการ (เช่น `app/index.tsx` หรือ `App.tsx`) เพื่อรันและจำลองการดึงส่งข้อมูลเครือข่าย

```tsx
import React, { useState, useEffect } from 'react';
import { 
  StyleSheet, 
  Text, 
  View, 
  TextInput, 
  TouchableOpacity, 
  FlatList, 
  ActivityIndicator, 
  Alert, 
  SafeAreaView, 
  KeyboardAvoidingView, 
  Platform 
} from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';

// โมเดลข้อมูลโน้ตข้อความ
interface Note {
  id: number;
  title: string;
  body: string;
}

const STORAGE_KEY = 'cached_notes';

export default function SynchronizedNoteKeeper() {
  const [notes, setNotes] = useState<Note[]>([]);
  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // 1. ตรวจจับข้อมูลตอนเปิดหน้าจอแรกสุด
  useEffect(() => {
    fetchNotes();
  }, []);

  // 2. ฟังก์ชันหลักในการดึงรายการโน้ต (GET)
  const fetchNotes = async () => {
    try {
      setIsLoading(true);
      // ส่งคำขอดึงข้อมูลจำกัดจำนวน 5 โพสต์ล่าสุด
      const response = await fetch('https://jsonplaceholder.typicode.com/posts?_limit=5');
      
      if (response.ok) {
        const remoteData = await response.json();
        setNotes(remoteData);
        // ทำการเซฟสำรองเก็บในเครื่องเป็น Offline Cache
        await AsyncStorage.setItem(STORAGE_KEY, JSON.stringify(remoteData));
      } else {
        throw new Error('เซิร์ฟเวอร์ขัดข้อง');
      }
    } catch (error) {
      // ดักจับกรณีออฟไลน์หรือเน็ตพัง ให้ดึงจาก AsyncStorage
      const localData = await AsyncStorage.getItem(STORAGE_KEY);
      if (localData) {
        setNotes(JSON.parse(localData));
      }
      Alert.alert(
        'สัญญาณขาดหาย',
        'ไม่สามารถดึงข้อมูลจากอินเทอร์เน็ตได้ ระบบทำการดึงข้อมูลล่าสุดที่บันทึกในเครื่องขึ้นแสดงผลทดแทน'
      );
    } finally {
      setIsLoading(false);
    }
  };

  // 3. ฟังก์ชันการส่งข้อมูลโน้ตใหม่ (POST)
  const handleAddNote = async () => {
    if (!title.trim() || !content.trim()) {
      Alert.alert('กรอกข้อมูลไม่ครบ', 'กรุณากรอกหัวข้อโน้ตและรายละเอียดให้ครบถ้วน');
      return;
    }

    try {
      setIsSubmitting(true);
      
      // สั่งส่งข้อมูลชนิด POST ไปเก็บที่ API ปลายทาง
      const response = await fetch('https://jsonplaceholder.typicode.com/posts', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json; charset=UTF-8',
        },
        body: JSON.stringify({
          title: title,
          body: content,
          userId: 1
        }),
      });

      if (response.ok) {
        const newNoteFromServer = await response.json();
        
        // จำลองโครงสร้างการซิงก์โดยนำโน้ตใหม่ไปต่อไว้ด้านบนสุดของสเตตลิสต์ปัจจุบัน
        const updatedNotes = [
          {
            id: newNoteFromServer.id, // รหัสไอดี 101 ที่ได้คืนมาจาก REST API จำลอง
            title: title,
            body: content
          },
          ...notes
        ];
        
        setNotes(updatedNotes);
        
        // อัปเดตไฟล์แคชออฟไลน์ในเครื่องให้มีโน้ตใหม่ติดตัวไปด้วย
        await AsyncStorage.setItem(STORAGE_KEY, JSON.stringify(updatedNotes));
        
        Alert.alert('สำเร็จ!', 'บันทึกโน้ตซิงก์ขึ้นระบบเซิร์ฟเวอร์เรียบร้อย');
        setTitle('');
        setContent('');
      } else {
        throw new Error('เกิดข้อผิดพลาดในการประมวลผลบนคลาวด์');
      }
    } catch (error) {
      Alert.alert('ส่งไม่สำเร็จ', 'ไม่สามารถบันทึกข้อมูลขึ้นเซิร์ฟเวอร์ได้ กรุณาเชื่อมต่ออินเทอร์เน็ต');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <SafeAreaView style={styles.safeArea}>
      <KeyboardAvoidingView 
        behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
        style={styles.container}
      >
        {/* หัวข้อแอป */}
        <View style={styles.header}>
          <Text style={styles.headerTitle}>🗒️ Synchronized Note Keeper</Text>
          <Text style={styles.headerSubtitle}>ซิงก์บันทึกผ่าน API และแคชข้อมูลออฟไลน์ถาวร</Text>
        </View>

        {/* แบบฟอร์มเขียนบันทึกส่งข้อมูล */}
        <View style={styles.formCard}>
          <Text style={styles.formLabel}>เขียนโน้ตชิ้นใหม่</Text>
          <TextInput
            style={styles.input}
            placeholder="หัวข้อโน้ต..."
            placeholderTextColor="#64748b"
            value={title}
            onChangeText={setTitle}
          />
          <TextInput
            style={[styles.input, styles.textArea]}
            placeholder="รายละเอียดเนื้อหา..."
            placeholderTextColor="#64748b"
            value={content}
            onChangeText={setContent}
            multiline
          />
          
          {isSubmitting ? (
            <ActivityIndicator size="small" color="#38bdf8" style={styles.spinner} />
          ) : (
            <TouchableOpacity style={styles.submitButton} onPress={handleAddNote}>
              <Text style={styles.submitButtonText}>ซิงก์โพสต์ขึ้นคลาวด์</Text>
            </TouchableOpacity>
          )}
        </View>

        {/* ส่วนแสดงรายการข้อมูลโน้ต */}
        <View style={styles.listContainer}>
          <View style={styles.listHeaderRow}>
            <Text style={styles.listTitle}>บันทึกของคุณในเครื่อง</Text>
            <TouchableOpacity onPress={fetchNotes} disabled={isLoading}>
              <Text style={styles.refreshText}>{isLoading ? 'กำลังโหลด...' : '🔄 รีเฟรชล่าสุด'}</Text>
            </TouchableOpacity>
          </View>

          {isLoading ? (
            <View style={styles.centerLoading}>
              <ActivityIndicator size="large" color="#38bdf8" />
              <Text style={styles.loadingText}>กำลังติดต่อดึงข้อมูล API...</Text>
            </View>
          ) : (
            <FlatList
              data={notes}
              keyExtractor={(item, index) => item.id.toString() + index}
              renderItem={({ item }) => (
                <View style={styles.noteCard}>
                  <Text style={styles.noteCardTitle}>📌 {item.title}</Text>
                  <Text style={styles.noteCardBody}>{item.body}</Text>
                  <View style={styles.badgeRow}>
                    <View style={styles.syncBadge}>
                      <Text style={styles.badgeText}>ID: {item.id} (Synced)</Text>
                    </View>
                  </View>
                </View>
              )}
              ListEmptyComponent={
                <View style={styles.emptyContainer}>
                  <Text style={styles.emptyText}>ไม่มีข้อมูลบันทึกในเครื่องขณะนี้</Text>
                </View>
              }
            />
          )}
        </View>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safeArea: {
    flex: 1,
    backgroundColor: '#0f172a',
  },
  container: {
    flex: 1,
    padding: 16,
  },
  header: {
    alignItems: 'center',
    marginVertical: 12,
  },
  headerTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#ffffff',
  },
  headerSubtitle: {
    fontSize: 12,
    color: '#94a3b8',
    marginTop: 4,
  },
  formCard: {
    backgroundColor: '#1e293b',
    borderRadius: 16,
    padding: 16,
    borderWidth: 1,
    borderColor: '#334155',
    marginBottom: 16,
  },
  formLabel: {
    color: '#38bdf8',
    fontWeight: 'bold',
    fontSize: 14,
    marginBottom: 10,
  },
  input: {
    backgroundColor: '#0f172a',
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#334155',
    color: '#ffffff',
    padding: 12,
    fontSize: 14,
    marginBottom: 10,
  },
  textArea: {
    height: 70,
    textAlignVertical: 'top',
  },
  submitButton: {
    backgroundColor: '#38bdf8',
    borderRadius: 8,
    height: 40,
    justifyContent: 'center',
    alignItems: 'center',
  },
  submitButtonText: {
    color: '#0f172a',
    fontWeight: 'bold',
    fontSize: 14,
  },
  spinner: {
    paddingVertical: 10,
  },
  listContainer: {
    flex: 1,
  },
  listHeaderRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 10,
  },
  listTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#ffffff',
  },
  refreshText: {
    color: '#38bdf8',
    fontSize: 13,
  },
  centerLoading: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  loadingText: {
    color: '#94a3b8',
    marginTop: 10,
    fontSize: 13,
  },
  noteCard: {
    backgroundColor: '#1e293b',
    borderRadius: 12,
    padding: 14,
    borderWidth: 1,
    borderColor: '#334155',
    marginBottom: 12,
  },
  noteCardTitle: {
    color: '#ffffff',
    fontWeight: 'bold',
    fontSize: 15,
    textTransform: 'capitalize',
    marginBottom: 6,
  },
  noteCardBody: {
    color: '#cbd5e1',
    fontSize: 13,
    lineHeight: 18,
  },
  badgeRow: {
    flexDirection: 'row',
    marginTop: 10,
  },
  syncBadge: {
    backgroundColor: '#0284c7',
    paddingVertical: 2,
    paddingHorizontal: 8,
    borderRadius: 4,
  },
  badgeText: {
    color: '#ffffff',
    fontSize: 10,
    fontWeight: 'bold',
  },
  emptyContainer: {
    alignItems: 'center',
    paddingVertical: 40,
  },
  emptyText: {
    color: '#64748b',
    fontSize: 14,
  },
});
```

---

← [ย้อนกลับแบบทดสอบ 03-quiz.md](./03-quiz.md) | [กลับหน้าสารบัญหลัก (Course Index)](../README.md) | [ศึกษาบทเรียนถัดไป บทที่ 9](../chapter-09-location-maps-sensors/) →
