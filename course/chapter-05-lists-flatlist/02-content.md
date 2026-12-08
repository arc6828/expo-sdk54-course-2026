# บทที่ 5 การแสดงผลรายการข้อมูลและประสิทธิภาพการทำงาน (Content)

ประสิทธิภาพและความลื่นไหลในการเลื่อนแสดงผลชุดข้อมูลขนาดใหญ่ (Scrolling Performance) เป็นปัจจัยสำคัญที่กำหนดคุณภาพและประสบการณ์การใช้งานของโมบายแอปพลิเคชัน การเลือกใช้คอมโพเนนต์แสดงรายการที่ไม่สอดคล้องกับปริมาณข้อมูลมักก่อให้เกิดปัญหาการใช้หน่วยความจำสูงและทำให้อัตราเฟรมลดลง บทเรียนนี้จึงมุ่งวิเคราะห์ข้อจำกัดของ ScrollView และอธิบายกลไกการทำงานของ FlatList และ SectionList ตลอดจนการเชื่อมต่อข้อมูลจาก REST API ระบบดึงหน้าจอเพื่อรีเฟรช และการโหลดข้อมูลแบบแบ่งหน้าอย่างต่อเนื่อง

---

## 5.1 ปัญหาประสิทธิภาพของ ScrollView กับข้อมูลขนาดใหญ่

คอมโพเนนต์ `ScrollView` มีลักษณะการเรนเดอร์ข้อมูลแบบกระตือรือร้น หรือ **Eager Rendering** ซึ่งหมายความว่าทันทีที่คอมโพเนนต์ถูกเปิดใช้งานบนหน้าจอ ระบบจะประมวลผลและวาดโครงสร้างของคอมโพเนนต์ลูกทุกชิ้นภายในรายการลงสู่หน่วยความจำหลัก (RAM) พร้อมกันในคราวเดียว แม้ว่าคอมโพเนนต์นี้จะมีจุดเด่นด้านความสะดวกในการจัดวางองค์ประกอบย่อยที่มีรูปแบบแตกต่างกันได้อย่างอิสระ แต่กลับมีข้อจำกัดร้ายแรงเมื่อต้องรองรับชุดข้อมูลจำนวนมาก เช่น รายการที่มีมากกว่า 100 รายการขึ้นไปหรือมีรูปภาพความละเอียดสูงประกอบ เนื่องจากระบบปฏิบัติการต้องสร้าง Native Views สะสมไว้ในหน่วยความจำจำนวนมหาศาล ส่งผลให้แอปพลิเคชันเกิดอาการหน่วง อัตราเฟรมตกลง (Frame Drops) และอาจปิดตัวเองลงอย่างกะทันหันเนื่องจากหน่วยความจำเต็ม (Out of Memory) ด้วยเหตุนี้ `ScrollView` จึงเหมาะสำหรับหน้ารายละเอียดทั่วไปหรือแบบฟอร์มที่มีจำนวนองค์ประกอบคงที่และไม่ยาวมากนักเท่านั้น

---

## 5.2 การแก้ไขด้วย FlatList ผ่านกลไก Virtualization และ Recycling

เพื่อแก้ไขปัญหาการแสดงผลข้อมูลจำนวนมากเกินขอบเขตหน้าจอ React Native ได้จัดเตรียมคอมโพเนนต์ **`FlatList`** (React Native, 2024) ซึ่งสืบทอดการทำงานมาจาก `VirtualizedList` โดยอาศัยกลไกเชิงสถาปัตยกรรมระดับเนทีฟในการบริหารจัดการพื้นที่หน่วยความจำผ่านหลักการสำคัญสองประการ

### 1) ระบบจำลองเสมือนจริง (Virtualization)
`FlatList` จะประมวลผลและวาดเฉพาะคอมโพเนนต์ของรายการที่กำลังปรากฏอยู่ในขอบเขตหน้าจอจริงเท่านั้น ร่วมกับพื้นที่สำรองล่วงหน้าบริเวณขอบบนและขอบล่างอีกเล็กน้อยที่เรียกว่า Window Buffer ส่วนข้อมูลอื่นที่อยู่นอกเหนือขอบเขตการมองเห็นจะยังไม่ถูกนำมาสร้างเป็นมุมมองเนทีฟจนกว่าผู้ใช้จะเลื่อนหน้าจอไปถึง

### 2) การหมุนเวียนมุมมองกลับมาใช้ใหม่ (Item View Recycling)
เมื่อผู้ใช้งานปัดนิ้วเลื่อนหน้าจอลง กล่องมุมมองของรายการที่เคลื่อนพ้นขอบจอด้านบนออกไปจะถูกนำกลับเข้าสู่คลังหมุนเวียนเพื่อล้างค่าเดิมและสวมข้อมูลชุดใหม่สำหรับรายการที่กำลังเลื่อนเข้ามาทางขอบจอด้านล่าง กลไกการนำมุมมองกลับมาใช้ซ้ำนี้ช่วยให้ปริมาณการใช้หน่วยความจำคงที่ตามขนาดของหน้าจอเสมอ ไม่ว่าชุดข้อมูลทั้งหมดจะมีจำนวนหนึ่งร้อยรายการหรือหนึ่งแสนรายการก็ตาม

---

## 5.3 โครงสร้างและพร็อพส์หลักของ FlatList (data, renderItem, keyExtractor)

การใช้งานคอมโพเนนต์ `FlatList` จำเป็นต้องกำหนดพร็อพส์พื้นฐานสามรายการที่ทำงานสอดประสานกันเสมอ เริ่มต้นจากพร็อพส์ `data` ซึ่งทำหน้าที่รับอาร์เรย์ของข้อมูลดิบทั้งหมดที่ต้องการนำมาแสดงผล ถัดมาคือพร็อพส์ `renderItem` ซึ่งรับฟังก์ชันสำหรับแปลงข้อมูลแต่ละรายการในอาร์เรย์ให้ออกมาเป็นโครงสร้าง JSX โดยรับพารามิเตอร์ในรูปแบบออบเจกต์ที่บรรจุ `{ item, index }` สำหรับเข้าถึงข้อมูลและลำดับดัชนี และพร็อพส์สุดท้ายคือ `keyExtractor` ซึ่งรับฟังก์ชันที่ส่งคืนค่าสตริงรหัสเอกลักษณ์เฉพาะตัว (Unique Key) ของแต่ละรายการ เพื่อช่วยให้กลไกเปรียบเทียบความเปลี่ยนแปลง (Diffing Engine) ของ React สามารถติดตามการเพิ่ม ลบ หรือสลับตำแหน่งของรายการได้อย่างแม่นยำโดยไม่ต้องวาดรายการทั้งหมดใหม่

```tsx
import { FlatList, Text, View, StyleSheet } from 'react-native';

const mockUsers = [
  { id: '1', name: 'สมชาย' },
  { id: '2', name: 'สมศรี' },
  { id: '3', name: 'สมหวัง' },
];

export default function UserList() {
  return (
    <FlatList
      data={mockUsers}
      keyExtractor={(item) => item.id} // ช่วยส่งคืนสตริงระบุคีย์ที่ไม่ซ้ำกัน
      renderItem={({ item }) => (
        <View style={styles.item}>
          <Text style={styles.itemText}>{item.name}</Text>
        </View>
      )}
    />
  );
}

const styles = StyleSheet.create({
  item: {
    padding: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#ccc',
  },
  itemText: {
    fontSize: 16,
  },
});
```

---

## 5.4 การดึงข้อมูลจาก REST API มาใช้ร่วมกับ FlatList

ในการพัฒนาระบบงานจริง ข้อมูลที่นำมาแสดงผลในรายการมักถูกดึงมาจากเซิร์ฟเวอร์ภายนอกผ่านระบบเครือข่าย ผู้พัฒนาสามารถประยุกต์ใช้คำสั่ง `fetch()` ร่วมกับ `useState` และ `useEffect` เพื่อร้องขอข้อมูลจากบริการจำลองอย่าง JSONPlaceholder (JSONPlaceholder, 2024) แล้วนำผลลัพธ์ที่ได้มาจัดเก็บในตัวแปรสถานะเพื่อส่งต่อให้แก่ `FlatList` ดังแสดงในตัวอย่างโค้ดต่อไปนี้

```tsx
import { useState, useEffect } from 'react';
import { 
  FlatList, 
  Text, 
  View, 
  ActivityIndicator, 
  StyleSheet, 
  SafeAreaView 
} from 'react-native';

interface Post {
  id: number;
  title: string;
  body: string;
}

export default function ApiListScreen() {
  const [posts, setPosts] = useState<Post[]>([]);
  const [loading, setLoading] = useState<boolean>(true);

  // 1. ฟังก์ชันดึงข้อมูลจาก REST API ของ JSONPlaceholder (JSONPlaceholder, 2024)
  const fetchPosts = async () => {
    try {
      setLoading(true);
      const response = await fetch('https://jsonplaceholder.typicode.com/posts?_limit=15');
      const data = await response.json();
      setPosts(data);
    } catch (error) {
      console.error('ดึงข้อมูลผิดพลาด:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPosts();
  }, []);

  // 2. แสดงตัวหมุนโหลดข้อมูลชั่วคราวหากเน็ตเวิร์กกำลังดึงข้อมูลอยู่
  if (loading) {
    return (
      <View style={styles.centerContainer}>
        <ActivityIndicator size="large" color="#38bdf8" />
        <Text style={styles.loadingText}>กำลังดึงข้อมูลโพสต์ล่าสุด...</Text>
      </View>
    );
  }

  return (
    <SafeAreaView style={styles.container}>
      <FlatList
        data={posts}
        keyExtractor={(item) => item.id.toString()}
        renderItem={({ item }) => (
          <View style={styles.postCard}>
            <Text style={styles.postTitle}>📌 {item.title}</Text>
            <Text style={styles.postBody}>{item.body}</Text>
          </View>
        )}
      />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0f172a',
  },
  centerContainer: {
    flex: 1,
    backgroundColor: '#0f172a',
    justifyContent: 'center',
    alignItems: 'center',
  },
  loadingText: {
    color: '#94a3b8',
    marginTop: 10,
  },
  postCard: {
    backgroundColor: '#1e293b',
    padding: 16,
    marginVertical: 8,
    marginHorizontal: 16,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: '#334155',
  },
  postTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#ffffff',
    textTransform: 'capitalize',
    marginBottom: 6,
  },
  postBody: {
    fontSize: 14,
    color: '#cbd5e1',
    lineHeight: 20,
  },
});
```

---

## 5.5 การปรับแต่งส่วนประกอบลิสต์ (Header, Footer, Item Separator และ ListEmptyComponent)

คอมโพเนนต์ `FlatList` ได้จัดเตรียมพร็อพส์อรรถประโยชน์สำหรับตกแต่งโครงสร้างส่วนขยายของตารางรายการได้อย่างครบถ้วนโดยไม่จำเป็นต้องนำ `FlatList` ไปวางซ้อนภายใน `ScrollView` ซึ่งอาจก่อให้เกิดความขัดแย้งของทิศทางการเลื่อนหน้าจอ ผู้พัฒนาสามารถกำหนด `ListHeaderComponent` เพื่อจัดวางส่วนหัวของรายการ เช่น ช่องค้นหา แบนเนอร์ประชาสัมพันธ์ หรือชื่อหมวดหมู่ที่จะเลื่อนไปพร้อมกับเนื้อหาในลิสต์ และใช้ `ListFooterComponent` สำหรับแสดงองค์ประกอบท้ายรายการ เช่น ปุ่มโหลดข้อมูลเพิ่มเติมหรือสัญลักษณ์หมุนแสดงสถานะการดึงข้อมูลหน้าถัดไป ในด้านการจัดระยะห่างระหว่างแถวสามารถใช้ `ItemSeparatorComponent` เพื่อแทรกเส้นคั่นหรือช่องว่างระหว่างรายการย่อยโดยระบบจะเว้นไม่วาดเส้นคั่นหลังรายการสุดท้ายให้อัตโนมัติ นอกจากนี้ยังมี `ListEmptyComponent` ซึ่งทำหน้าที่แสดงข้อความหรือภาพประกอบแจ้งเตือนผู้ใช้งานอย่างเป็นมิตรในกรณีที่อาร์เรย์ในพร็อพส์ `data` มีจำนวนสมาชิกเป็นศูนย์

---

## 5.6 ฟีเจอร์ Pull-to-Refresh และ Infinite Scroll (onEndReached)

### 1) ระบบดึงหน้าจอเพื่อรีเฟรชข้อมูล (Pull-to-Refresh)
ระบบ Pull-to-Refresh ช่วยให้ผู้ใช้งานสามารถลากนิ้วจากด้านบนของรายการลงมาเพื่อสั่งดึงข้อมูลชุดล่าสุดจากเซิร์ฟเวอร์ได้ตามต้องการ กลไกนี้ควบคุมผ่านพร็อพส์หลักสองตัวร่วมกัน ได้แก่ พร็อพส์ `refreshing` ซึ่งรับค่าตรรกะ Boolean เพื่อระบุว่าระบบกำลังอยู่ในระหว่างการร้องขอข้อมูลรอบใหม่และต้องแสดงสัญลักษณ์หมุนโหลดที่ขอบบนของรายการ และพร็อพส์ `onRefresh` ซึ่งรับฟังก์ชันที่จะถูกเรียกทำงานโดยอัตโนมัติทันทีที่ตรวจพบการลากดึงหน้าจอลงมาจากแถวบนสุด

### 2) ระบบเลื่อนลงสุดเพื่อดาวน์โหลดข้อมูลต่อเนื่อง (Infinite Scroll)
การทำ Infinite Scroll เป็นรูปแบบมาตรฐานสำหรับการแสดงผลข้อมูลแบบแบ่งหน้า (Pagination) บนแอปพลิเคชันสื่อสังคมออนไลน์หรือคลังสินค้าขนาดใหญ่ โดยอาศัยพร็อพส์ `onEndReached` สำหรับผูกฟังก์ชันที่จะถูกกระตุ้นให้ดึงข้อมูลหน้าถัดไปเมื่อผู้ใช้งานเลื่อนรายการเข้าใกล้ส่วนท้ายสุด ทำงานควบคู่กับพร็อพส์ `onEndReachedThreshold` ซึ่งใช้กำหนดสัดส่วนระยะห่างจากขอบล่างสุดของเนื้อหาในรูปตัวเลขทศนิยม เช่น การกำหนดค่าเป็น `0.5` หมายถึงการสั่งให้ระบบเริ่มเรียกฟังก์ชันโหลดข้อมูลชุดถัดไปทันทีเมื่อเลื่อนลงมาถึงกึ่งกลางของความยาวหน้าจอสุดท้าย ช่วยให้ข้อมูลใหม่ถูกนำมาต่อท้ายอย่างราบรื่นก่อนที่ผู้ใช้จะเลื่อนถึงจุดสิ้นสุดจริง

---

## 5.7 การจัดกลุ่มข้อมูลด้วย SectionList

ในกรณีที่ชุดข้อมูลจำเป็นต้องถูกจำแนกออกเป็นหมวดหมู่อย่างชัดเจน เช่น สมุดรายชื่อผู้ติดต่อเรียงตามตัวอักษร หรือรายการอาหารแยกตามประเภทอาหาร คอมโพเนนต์ `SectionList` (React Native, 2024) ได้รับการออกแบบมาเพื่อรองรับการแสดงผลแบบแบ่งกลุ่มพร้อมส่วนหัวของแต่ละหมวดหมู่อย่างมีประสิทธิภาพ

### โครงสร้างข้อมูลสำหรับ SectionList
ข้อมูลที่ส่งเข้าสู่พร็อพส์ `sections` ของ `SectionList` ต้องจัดอยู่ในรูปแบบอาร์เรย์ของออบเจกต์ โดยแต่ละออบเจกต์แทนหนึ่งหมวดหมู่ซึ่งประกอบด้วยคีย์สำหรับระบุชื่อกลุ่ม เช่น `title` และคีย์ชื่อ `data` ที่ต้องเป็นอาร์เรย์บรรจุรายการย่อยภายในหมวดหมู่นั้น ดังแสดงในตัวอย่างโค้ดต่อไปนี้

```tsx
import { SectionList, Text, View, StyleSheet, SafeAreaView } from 'react-native';

const MENU_DATA = [
  {
    title: 'ของคาว (Main Dishes)',
    data: ['ข้าวผัดปู', 'ต้มยำกุ้งน้ำข้น', 'ผัดไทยกุ้งสด'],
  },
  {
    title: 'เครื่องดื่ม (Drinks)',
    data: ['ชาไทยนมสด', 'กาแฟอเมริกาโน่เย็น'],
  },
];

export default function RestaurantMenu() {
  return (
    <SafeAreaView style={{ flex: 1 }}>
      <SectionList
        sections={MENU_DATA}
        keyExtractor={(item, index) => item + index}
        // ฟังก์ชันวาดเมนูอาหารย่อยแต่ละตัว
        renderItem={({ item }) => (
          <View style={styles.item}>
            <Text style={styles.itemText}>{item}</Text>
          </View>
        )}
        // ฟังก์ชันวาดป้ายแถบหัวข้อกลุ่ม (Sticky Header)
        renderSectionHeader={({ section: { title } }) => (
          <View style={styles.header}>
            <Text style={styles.headerText}>{title}</Text>
          </View>
        )}
      />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  header: {
    backgroundColor: '#3b82f6',
    padding: 10,
  },
  headerText: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#ffffff',
  },
  item: {
    padding: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#e2e8f0',
  },
  itemText: {
    fontSize: 15,
  },
});
```

---

## สรุปท้ายบทเรียน

การเลือกใช้คอมโพเนนต์สำหรับแสดงผลรายการข้อมูลใน React Native ส่งผลโดยตรงต่อการใช้หน่วยความจำและความลื่นไหลของแอปพลิเคชัน คอมโพเนนต์ `ScrollView` ประมวลผลแบบ Eager Rendering โดยสร้างมุมมองลูกทุกชิ้นไว้ในหน่วยความจำพร้อมกัน จึงเหมาะสำหรับเนื้อหาขนาดสั้นที่มีจำนวนองค์ประกอบแน่นอน ในขณะที่ `FlatList` แก้ปัญหาข้อมูลขนาดใหญ่ด้วยกลไก Virtualization ที่เรนเดอร์เฉพาะรายการในขอบเขตหน้าจอและกลไก Item View Recycling ที่นำมุมมองซึ่งเลื่อนพ้นขอบจอแล้วกลับมาสวมข้อมูลชุดใหม่ การใช้งาน `FlatList` ต้องอาศัยพร็อพส์หลักสามส่วน ได้แก่ `data` สำหรับรับอาร์เรย์ข้อมูล `renderItem` สำหรับสร้างโครงสร้าง JSX ของแต่ละแถว และ `keyExtractor` สำหรับกำหนดคีย์เอกลักษณ์เพื่อเพิ่มประสิทธิภาพในการตรวจสอบความเปลี่ยนแปลงของรายการ

นอกจากความสามารถพื้นฐานในการวาดรายการแล้ว `FlatList` ยังสามารถทำงานร่วมกับคำสั่ง `fetch()` และ `useEffect` เพื่อดึงข้อมูลจาก REST API มาแสดงผลแบบไดนามิก พร้อมรองรับการตกแต่งส่วนหัว ส่วนท้าย เส้นคั่นรายการ และหน้าจอแจ้งเตือนกรณีข้อมูลว่างผ่านพร็อพส์เสริมอย่างครบถ้วน ทั้งยังสนับสนุนปฏิสัมพันธ์สมัยใหม่ด้วยระบบ Pull-to-Refresh ผ่านพร็อพส์ `refreshing` และ `onRefresh` ตลอดจนระบบ Infinite Scroll สำหรับโหลดข้อมูลแบบแบ่งหน้าผ่าน `onEndReached` และ `onEndReachedThreshold` ส่วนในกรณีที่ข้อมูลมีลักษณะจำแนกตามหมวดหมู่ ผู้พัฒนาสามารถเลือกใช้ `SectionList` ซึ่งรองรับโครงสร้างข้อมูลแบบกลุ่มและแสดงแถบหัวข้อหมวดหมู่ค้างไว้ด้านบนขณะเลื่อนหน้าจอได้อย่างเป็นระเบียบ

---

## แหล่งข้อมูลอ้างอิง

* JSONPlaceholder. (2024). *JSONPlaceholder - Free Fake REST API*. จาก https://jsonplaceholder.typicode.com/
* React Native. (2024). *FlatList API Reference*. จาก https://reactnative.dev/docs/flatlist
* React Native. (2024). *SectionList API Reference*. จาก https://reactnative.dev/docs/sectionlist

---

← [ย้อนกลับแผนการสอน 01-lesson-plan.md](./01-lesson-plan.md) | [กลับหน้าสารบัญหลัก (Course Index)](../README.md) | [ทำแบบทดสอบถัดไป 03-quiz.md](./03-quiz.md) →
