# ปฏิบัติการบทที่ 6 การสร้างระบบนำทางหน้าข้อมูลจุดท่องเที่ยวแบบไดนามิก (Lab)

ปฏิบัติการนี้มุ่งฝึกทักษะการประยุกต์ใช้งานระบบจัดเส้นทางเดินหน้าจอตามโครงสร้างโฟลเดอร์และไฟล์ของ Expo Router โดยผู้เรียนจะได้พัฒนาแอปพลิเคชันแนะแนวแหล่งท่องเที่ยวออนไลน์ (Travel Guide and Destinations Directory) ซึ่งเชื่อมโยงการทำงานจากหน้าจอรายการหลักเข้าสู่หน้ารายละเอียดรายเมืองพร้อมส่งผ่านค่าตัวแปรพารามิเตอร์แบบไดนามิกข้ามหน้าจอ

---

## 1) วัตถุประสงค์การเรียนรู้
1.1) สามารถออกแบบและตั้งค่าสถาปัตยกรรมระบบนำทางแบบซ้อนทับ (`Stack`) ด้วยไฟล์ `_layout.tsx`
1.2) สามารถเขียนฟังก์ชันนำทางไปยังจุดหมายปลายทางต่าง ๆ โดยเรียกใช้ออบเจกต์คำสั่ง `router`
1.3) สามารถกำหนดโครงสร้างไฟล์ในรูปแบบเส้นทางไดนามิก (`app/destination/[id].tsx`) เพื่อรองรับการรับค่าพารามิเตอร์
1.4) สามารถเรียกใช้ `useLocalSearchParams` Hook เพื่ออ่านค่ารหัสประจำเมืองและนำมาแสดงผลเนื้อหาเฉพาะรายการได้สำเร็จ
1.5) สามารถอัปเดตข้อความและรูปแบบแถบส่วนหัวของหน้าจอแบบไดนามิกผ่านคอมโพเนนต์ `<Stack.Screen>`

---

## 2) โจทย์และข้อกำหนดปฏิบัติการ
ผู้เรียนต้องจัดวางโครงสร้างไฟล์ระบบนำทางของแอปพลิเคชันภายใต้โฟลเดอร์หลัก `app/` จำนวน 3 ไฟล์ ได้แก่ ไฟล์ `app/_layout.tsx` สำหรับทำหน้าที่เป็นเลย์เอาต์ควบคุม Stack หลัก ไฟล์ `app/index.tsx` สำหรับเป็นหน้าหลักแสดงรายการการ์ดเมืองท่องเที่ยว และไฟล์เส้นทางไดนามิก `app/destination/[id].tsx` สำหรับแสดงหน้ารายละเอียดเจาะลึกเฉพาะเมืองตามรหัสพารามิเตอร์

รายละเอียดและเงื่อนไขการพัฒนาระบบนำทางแบ่งออกเป็น 3 ส่วนหลักตามข้อกำหนดต่อไปนี้

2.1) ส่วนเลย์เอาต์หลักในไฟล์ `app/_layout.tsx` ให้กำหนดโครงสร้างการนำทางเป็นระบบ `<Stack>` พร้อมตกแต่งแถบส่วนหัวด้านบนด้วยพื้นหลังโทนสีน้ำเงินเข้ม (`#0f172a`) ตัวอักษรหัวเรื่องสีขาว และกำหนดสีของปุ่มกดย้อนกลับเป็นสีฟ้าสว่าง (`#38bdf8`) สำหรับแสดงผลบนหน้าจอย่อยโดยอัตโนมัติ

2.2) ส่วนหน้าหลักรวมจุดท่องเที่ยวในไฟล์ `app/index.tsx` ให้จัดเตรียมอาร์เรย์ข้อมูลจำลองของเมืองท่องเที่ยว เช่น โตเกียว ปารีส และนิวยอร์ก ซึ่งประกอบด้วยรหัสประจำตัว ชื่อเมือง ชื่อประเทศ และลิงก์รูปภาพ จากนั้นนำมาแสดงผลเป็นรายการการ์ดด้วย `FlatList` เมื่อผู้เรียนกดสัมผัสที่การ์ดเมืองใดก็ตามให้เรียกคำสั่ง `router.push()` เพื่อเปลี่ยนหน้าไปยังหน้ารายละเอียดของเมืองนั้นพร้อมแนบรหัสประจำเมืองในพาธและส่งชื่อเมืองผ่าน Query String

2.3) ส่วนหน้ารายละเอียดจุดท่องเที่ยวแบบไดนามิกในไฟล์ `app/destination/[id].tsx` ให้ดึงค่ารหัสประจำตัวและชื่อเมืองจากเส้นทางด้วย `useLocalSearchParams` Hook พร้อมสั่งเปลี่ยนข้อความบนแถบส่วนหัวด้านบนสุดให้แสดงชื่อเมืองตามพารามิเตอร์ที่ได้รับผ่านคอมโพเนนต์ `<Stack.Screen>` จากนั้นแสดงภาพปกและคำบรรยายของเมืองดังกล่าวควบคู่กับปุ่มย้อนกลับหน้าหลักที่ควบคุมด้วย `Pressable` เพื่อเรียกคำสั่ง `router.back()`

---

## 3) ขั้นตอนการลงมือปฏิบัติ

### ขั้นตอนที่ 1 แนวทางการตั้งค่าเลย์เอาต์นำทาง Stack ในไฟล์ `app/_layout.tsx`
1) นำเข้าคอมโพเนนต์ `Stack` จากไลบรารี `expo-router` และส่งออกฟังก์ชันคอมโพเนนต์ `RootLayout`
2) กำหนดพร็อพส์ `screenOptions` บน `<Stack>` เพื่อควบคุมธีมส่วนหัวของทุกหน้าจอร่วมกัน โดยตั้งค่า `headerStyle` ให้มีสีพื้นหลัง `#0f172a` ตั้งค่า `headerTintColor` เป็น `#38bdf8` และตั้งค่า `contentStyle` ให้พื้นหลังหน้าจอเป็นสี `#0f172a`
3) ภายใน `<Stack>` ให้ประกาศ `<Stack.Screen name="index" />` โดยกำหนด `options` ให้แสดงชื่อหัวเรื่องของหน้าแรก และประกาศ `<Stack.Screen name="destination/[id]" />` สำหรับรองรับหน้าจอย่อยแบบไดนามิก

---

### ขั้นตอนที่ 2 แนวทางการสร้างรายการเมืองและส่งพารามิเตอร์ในไฟล์ `app/index.tsx`
1) นำเข้าออบเจกต์ `router` จากไลบรารี `expo-router` และสร้างอาร์เรย์ข้อมูลจำลองของเมืองท่องเที่ยวอย่างน้อย 3 เมือง โดยแต่ละออบเจกต์เก็บค่า `id`, `name`, `country` และลิงก์รูปภาพ `image`
2) นำอาร์เรย์ข้อมูลไปแสดงผลด้วยคอมโพเนนต์ `<FlatList>` โดยเรนเดอร์แต่ละแถวเป็นการ์ด `<Pressable>` ที่แสดงรูปภาพตัวอย่าง ชื่อเมือง และชื่อประเทศ
3) ผูกเหตุการณ์ `onPress` ของการ์ดแต่ละใบเข้ากับคำสั่ง `router.push()` โดยส่งเส้นทางไดนามิกที่แนบรหัส `id` ในพาธควบคู่กับพารามิเตอร์ `cityName` ในรูปแบบ Query String เช่น `/destination/1` พร้อมพ่วงค่าชื่อเมือง

---

### ขั้นตอนที่ 3 แนวทางการรับพารามิเตอร์และแสดงรายละเอียดในไฟล์ `app/destination/[id].tsx`
1) สร้างโฟลเดอร์ย่อยและไฟล์ตามเส้นทาง `app/destination/[id].tsx` จากนั้นนำเข้า `useLocalSearchParams`, `router` และ `Stack` จากไลบรารี `expo-router`
2) ดึงค่ารหัส `id` และชื่อเมือง `cityName` ที่ส่งมาจากหน้าหลักด้วยคำสั่ง `useLocalSearchParams<{ id: string; cityName?: string }>()` แล้วนำรหัส `id` ไปค้นหาข้อมูลคำบรรยาย คะแนนความนิยม และภาพปกของเมืองนั้นจากออบเจกต์ข้อมูลจำลอง พร้อมจัดการหน้าจอแจ้งเตือนกรณีไม่พบรหัสเมืองที่ระบุ
3) วางคอมโพเนนต์ `<Stack.Screen options={{ title: cityName }} />` ไว้ภายในโครงสร้าง JSX เพื่อเปลี่ยนข้อความหัวเรื่องบนแถบนำทางด้านบนตามชื่อเมืองแบบไดนามิก และสร้างปุ่ม `<Pressable>` ด้านล่างคำบรรยายที่เรียกใช้เมธอด `router.back()` เพื่อพากลับไปยังหน้าหลัก

---

## 4. โค้ดเฉลยฉบับสมบูรณ์ (Complete Solution)

ผู้เรียนสามารถนำข้อมูลชุดโค้ดเฉลยเต็มรูปแบบด้านล่างนี้แยกบันทึกตามเส้นทางไฟล์ของโปรเจกต์ เพื่อทดสอบการเปลี่ยนหน้าจอส่งผ่านพารามิเตอร์ที่สวยงามแบบเนทีฟ:

### 4.1 ซอร์สโค้ดไฟล์เลย์เอาต์: `app/_layout.tsx`
```tsx
import { Stack } from 'expo-router';

export default function RootLayout() {
  return (
    <Stack
      screenOptions={{
        headerStyle: {
          backgroundColor: '#0f172a',
        },
        headerTintColor: '#38bdf8',
        headerTitleStyle: {
          fontWeight: 'bold',
          color: '#ffffff',
        },
        contentStyle: {
          backgroundColor: '#0f172a',
        }
      }}
    >
      <Stack.Screen 
        name="index" 
        options={{ title: 'จุดหมายปลายทางยอดนิยม' }} 
      />
      <Stack.Screen 
        name="destination/[id]" 
        options={{ title: 'รายละเอียดสถานที่ท่องเที่ยว' }} 
      />
    </Stack>
  );
}
```

### 4.2 ซอร์สโค้ดหน้าหลักสารบัญเมือง: `app/index.tsx`
```tsx
import { View, Text, FlatList, Pressable, Image, StyleSheet } from 'react-native';
import { router } from 'expo-router';

const DESTINATIONS = [
  { id: '1', name: 'โตเกียว (Tokyo)', country: 'ประเทศญี่ปุ่น', image: 'https://images.unsplash.com/photo-1540959733332-eab4deceeaf7?w=300' },
  { id: '2', name: 'ปารีส (Paris)', country: 'ประเทศฝรั่งเศส', image: 'https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=300' },
  { id: '3', name: 'นิวยอร์ก (New York)', country: 'สหรัฐอเมริกา', image: 'https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?w=300' },
];

export default function HomeList() {
  return (
    <View style={styles.container}>
      <Text style={styles.listHeader}>สำรวจเมืองในฝันของคุณ</Text>
      
      <FlatList
        data={DESTINATIONS}
        keyExtractor={(item) => item.id}
        renderItem={({ item }) => (
          <Pressable
            onPress={() => router.push(`/destination/${item.id}?cityName=${item.name}`)}
            style={({ pressed }) => [
              styles.card,
              { transform: [{ scale: pressed ? 0.98 : 1.0 }] }
            ]}
          >
            <Image source={{ uri: item.image }} style={styles.image} />
            <View style={styles.info}>
              <Text style={styles.title}>{item.name}</Text>
              <Text style={styles.subtitle}>{item.country}</Text>
            </View>
            <Text style={styles.arrowIcon}>chevron-right ➔</Text>
          </Pressable>
        )}
        contentContainerStyle={styles.list}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0f172a',
    paddingHorizontal: 16,
  },
  listHeader: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#94a3b8',
    marginVertical: 16,
  },
  list: {
    paddingBottom: 20,
  },
  card: {
    flexDirection: 'row',
    backgroundColor: '#1e293b',
    borderRadius: 16,
    borderWidth: 1,
    borderColor: '#334155',
    marginBottom: 16,
    padding: 12,
    alignItems: 'center',
  },
  image: {
    width: 70,
    height: 70,
    borderRadius: 12,
    backgroundColor: '#334155',
  },
  info: {
    flex: 1,
    marginLeft: 16,
  },
  title: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#ffffff',
  },
  subtitle: {
    fontSize: 13,
    color: '#94a3b8',
    marginTop: 4,
  },
  arrowIcon: {
    color: '#38bdf8',
    fontSize: 12,
    fontWeight: 'bold',
    marginRight: 4,
  },
});
```

### 4.3 ซอร์สโค้ดหน้าแสดงผลละเอียดท่องเที่ยว: `app/destination/[id].tsx`
```tsx
import { useLocalSearchParams, router, Stack } from 'expo-router';
import { View, Text, Image, Pressable, StyleSheet, ScrollView } from 'react-native';

const DESTINATION_DETAILS: Record<string, { desc: string; rating: string; cover: string }> = {
  '1': { 
    desc: 'โตเกียว เมืองหลวงของญี่ปุ่น ผสมผสานความทันสมัยจากตึกระฟ้าและวัฒนธรรมโบราณจากวัดและศาลเจ้าได้อย่างลงตัว มีแหล่งช้อปปิ้งและอาหารเลิศรสรอคุณอยู่ ไม่ว่าจะเป็นการเดินชมย่านชิบูย่า พักผ่อนที่สวนอูเอโนะ หรือสัมผัสอาหารรสชาติแท้ๆ ในย่านชินจูกุ', 
    rating: '⭐ 4.9 / 5',
    cover: 'https://images.unsplash.com/photo-1540959733332-eab4deceeaf7?w=600'
  },
  '2': { 
    desc: 'ปารีส เมืองหลวงแห่งแฟชั่นและศิลปะของฝรั่งเศส เต็มไปด้วยสถาปัตยกรรมสุดคลาสสิก หอไอเฟล พิพิธภัณฑ์ลูฟร์ และบรรยากาศสุดโรแมนติกริมแม่น้ำแซน การเดินชมสตรีทคาเฟ่ที่มีกลิ่นอายย้อนยุคริมทาง ชิมครัวซองต์อบสดใหม่ และชมแสงสีวิจิตรในยามค่ำคืน', 
    rating: '⭐ 4.8 / 5',
    cover: 'https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=600'
  },
  '3': { 
    desc: 'นิวยอร์ก นครที่ไม่เคยหลับใหลของสหรัฐฯ แหล่งรวมความบันเทิงระดับโลก ไทม์สแควร์ เซ็นทรัลพาร์ก โรงละครบรอดเวย์ และความหลากหลายทางวัฒนธรรม ตลอดจนตึกเอ็มไพร์สเตตที่ตั้งตระหง่านท้าทายทุกสายตาผู้มาเยือนจากทั่วสารทิศ', 
    rating: '⭐ 4.7 / 5',
    cover: 'https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?w=600'
  },
};

export default function DestinationDetail() {
  const { id, cityName } = useLocalSearchParams<{ id: string; cityName?: string }>();
  
  const detail = DESTINATION_DETAILS[id];

  if (!detail) {
    return (
      <View style={styles.centerContainer}>
        <Text style={styles.errorText}>ไม่พบข้อมูลเมืองท่องเที่ยวนี้</Text>
        <Pressable onPress={() => router.back()} style={styles.backButton}>
          <Text style={styles.backButtonText}>ย้อนกลับหน้าแรก</Text>
        </Pressable>
      </View>
    );
  }

  return (
    <ScrollView style={styles.container}>
      {/* ตั้งค่าหัวข้อหน้าจอแบบไดนามิกอิงตามชื่อเมือง */}
      <Stack.Screen options={{ title: cityName || 'รายละเอียดสถานที่' }} />

      <Image source={{ uri: detail.cover }} style={styles.coverImage} />
      
      <View style={styles.content}>
        <Text style={styles.title}>{cityName}</Text>
        <View style={styles.ratingBadge}>
          <Text style={styles.ratingText}>{detail.rating}</Text>
        </View>
        
        <Text style={styles.sectionTitle}>เกี่ยวกับสถานที่นี้</Text>
        <Text style={styles.desc}>{detail.desc}</Text>

        <Pressable 
          onPress={() => router.back()} 
          style={({ pressed }) => [
            styles.backButton,
            pressed ? styles.backButtonPressed : null
          ]}
        >
          <Text style={styles.backButtonText}>ย้อนกลับหน้าหลัก</Text>
        </Pressable>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0f172a',
  },
  centerContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#0f172a',
    padding: 20,
  },
  coverImage: {
    width: '100%',
    height: 250,
    backgroundColor: '#334155',
  },
  content: {
    padding: 20,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#ffffff',
  },
  ratingBadge: {
    backgroundColor: '#1e293b',
    borderWidth: 1,
    borderColor: '#334155',
    alignSelf: 'flex-start',
    paddingVertical: 4,
    paddingHorizontal: 10,
    borderRadius: 8,
    marginTop: 8,
    marginBottom: 20,
  },
  ratingText: {
    color: '#fbbf24',
    fontSize: 13,
    fontWeight: 'bold',
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#38bdf8',
    marginBottom: 8,
  },
  desc: {
    fontSize: 15,
    color: '#cbd5e1',
    lineHeight: 24,
    marginBottom: 28,
  },
  backButton: {
    backgroundColor: '#38bdf8',
    height: 48,
    borderRadius: 12,
    justifyContent: 'center',
    alignItems: 'center',
    marginTop: 10,
    marginBottom: 20,
  },
  backButtonPressed: {
    backgroundColor: '#0ea5e9',
  },
  backButtonText: {
    color: '#0f172a',
    fontSize: 16,
    fontWeight: 'bold',
  },
  errorText: {
    color: '#f43f5e',
    fontSize: 16,
    marginBottom: 20,
    fontWeight: 'bold',
  },
});
```

---

← [ย้อนกลับแบบทดสอบ 03-quiz.md](./03-quiz.md) | [กลับหน้าสารบัญหลัก (Course Index)](../README.md) | [ศึกษาบทเรียนถัดไป บทที่ 7](../chapter-07-styling-icons-images/) →
