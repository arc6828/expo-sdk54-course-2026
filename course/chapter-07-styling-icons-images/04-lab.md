# ปฏิบัติการบทที่ 7 การสร้างการ์ดโปรไฟล์พรีเมียมรองรับระบบสลับธีม (Lab)

ปฏิบัติการนี้มุ่งฝึกทักษะการประยุกต์ใช้งานสไตล์ระดับสูงในระบบ React Native โดยผู้เรียนจะได้ออกแบบและพัฒนาหน้าแดชบอร์ดการ์ดโปรไฟล์ระดับพรีเมียม (Premium Profile Card Dashboard) ที่นำเข้าแบบอักษรพิเศษมาใช้งาน จัดวางจุดสัญลักษณ์ทับซ้อนด้วยพิกัดสัมบูรณ์ (`absolute`) แสดงผลรูปภาพโปรไฟล์ผ่านไลบรารี `expo-image` พร้อมจำลองเฉดสีตัวอย่างด้วยรหัส Blurhash และปรับเปลี่ยนชุดสีอัตโนมัติตามโหมดมืด (Dark Mode) ของอุปกรณ์ปลายทาง

---

## 1) วัตถุประสงค์การเรียนรู้
1.1) สามารถประยุกต์ใช้พิกัดตำแหน่งสัมบูรณ์ `position: 'absolute'` ในการวางสัญลักษณ์สถานะออนไลน์ (Online Status Badge) ทับซ้อนบนรูปภาพโปรไฟล์
1.2) สามารถติดตั้ง โหลด และใช้งานแบบอักษรพิเศษ (Custom Fonts) ผ่านระบบของ `expo-font` ร่วมกับการควบคุม `expo-splash-screen`
1.3) สามารถเรียกใช้และจัดสไตล์สัญลักษณ์เวกเตอร์ไอคอนด้วยไลบรารี `@expo/vector-icons`
1.4) สามารถเพิ่มประสิทธิภาพและความลื่นไหลของการโหลดภาพโปรไฟล์ด้วย `expo-image` พร้อมกำหนดค่า `placeholder` แบบ Blurhash และการเปลี่ยนผ่านภาพด้วย `transition`
1.5) สามารถตรวจสอบสถานะโทนสีของระบบปฏิบัติการและสลับชุดสีตามโหมดสว่างหรือโหมดมืดด้วย `useColorScheme` Hook

---

## 2) โจทย์และข้อกำหนดปฏิบัติการ (Requirements)

ผู้เรียนต้องสร้างโครงสร้างคอมโพเนนต์หน้าจอการ์ดโปรไฟล์ส่วนตัว (Profile Dashboard Screen) ให้ครบถ้วนตามข้อกำหนดแต่ละส่วนต่อไปนี้

2.1) การโหลดทรัพยากรระบบ กำหนดให้แอปพลิเคชันโหลดไฟล์แบบอักษรจำนวน 2 รูปแบบ ได้แก่ `Prompt-Regular` สำหรับเนื้อหาทั่วไป และ `Prompt-Bold` สำหรับชื่อโปรไฟล์และหัวข้อสำคัญ โดยตรึงหน้าจอ Splash Screen ค้างไว้จนกว่าจะโหลดแบบอักษรเสร็จสมบูรณ์ และต้องสั่งซ่อนหน้าจอเริ่มต้นทันทีหากตรวจพบข้อผิดพลาดในการโหลดไฟล์เพื่อป้องกันอาการหน้าจอค้าง

2.2) การจัดองค์ประกอบส่วนโปรไฟล์ กำหนดให้แสดงกรอบภาพโปรไฟล์ทรงกลมด้วยคอมโพเนนต์ `Image` จาก `expo-image` ที่ดึงภาพผ่านเครือข่าย พร้อมตั้งค่า `placeholder` เป็นรหัส Blurhash และกำหนด `transition` เท่ากับ 500 มิลลิวินาที จากนั้นวางจุดวงกลมสีเขียว (`#22c55e`) แสดงสถานะออนไลน์ทับซ้อนบริเวณมุมขวาล่างของกรอบภาพด้วยสไตล์ `position: 'absolute'` และแสดงชื่อจริง ตำแหน่งงาน รวมถึงประวัติย่อด้วยตระกูลอักษร `Prompt-Bold` และ `Prompt-Regular`

2.3) ตารางชุดปุ่มคำสั่งด่วน กำหนดให้สร้างแถวปุ่มกดรูปแบบการ์ดย่อยจำนวน 3 ปุ่ม ได้แก่ ปุ่มส่งอีเมล ปุ่มส่งข้อความ และปุ่มแชร์ข้อมูล โดยภายในแต่ละปุ่มต้องแสดงสัญลักษณ์เวกเตอร์ไอคอนจากไลบรารี `@expo/vector-icons` เช่น ไอคอน `mail` ไอคอน `chatbubble-ellipses-outline` และไอคอน `share-2`

2.4) การสลับโทนสีตามระบบปฏิบัติการ กำหนดให้อ่านค่าธีมปัจจุบันของเครื่องด้วยฟังก์ชัน `useColorScheme()` หากระบบอยู่ในโหมดสว่าง (Light Theme) ให้ใช้พื้นหลังสี `#f8fafc` พื้นการ์ดสี `#ffffff` และตัวอักษรสี `#0f172a` แต่หากอยู่ในโหมดมืด (Dark Theme) ให้สลับพื้นหลังเป็นสี `#0f172a` พื้นการ์ดสี `#1e293b` ตัวอักษรสีขาว `#ffffff` และเส้นขอบสี `#334155`

---

## 3) ขั้นตอนการลงมือปฏิบัติ (Step-by-Step Tutorial)

### ขั้นตอนที่ 1 ติดตั้งไลบรารีและจัดสรรทรัพยากรฟอนต์

1) เปิดเทอร์มินัลในโฟลเดอร์โครงการและรันคำสั่งติดตั้งไลบรารีหลักสำหรับการจัดการแบบอักษร หน้าจอเริ่มต้น และรูปภาพประสิทธิภาพสูง

```bash
npx expo install expo-font expo-splash-screen expo-image
```

2) จัดเตรียมไฟล์แบบอักษร `Prompt-Regular.ttf` และ `Prompt-Bold.ttf` นำไปบันทึกไว้ในไดเรกทอรี `assets/fonts/` ของโครงการให้พร้อมสำหรับการอ้างอิง

### ขั้นตอนที่ 2 แนวทางการโหลดแบบอักษรและการควบคุม Splash Screen
1) นำเข้า `useFonts` จาก `expo-font` โมดูล `SplashScreen` จาก `expo-splash-screen` คอมโพเนนต์ `Image` จาก `expo-image` ชุดไอคอนจาก `@expo/vector-icons` และฟังก์ชัน `useColorScheme` จาก `react-native`
2) เรียกคำสั่ง `SplashScreen.preventAutoHideAsync()` ไว้ที่ระดับบนสุดของไฟล์นอกฟังก์ชันคอมโพเนนต์ จากนั้นภายในคอมโพเนนต์ให้โหลดไฟล์ฟอนต์ทั้ง 2 น้ำหนักผ่าน `useFonts` และใช้ `useEffect` ตรวจสอบเมื่อ `fontsLoaded` เป็นจริงหรือเกิด `error` เพื่อสั่ง `SplashScreen.hideAsync()` โดยหากฟอนต์ยังโหลดไม่เสร็จให้คืนค่า `null` ชั่วคราว

### ขั้นตอนที่ 3 แนวทางการจัดวางป้ายสถานะซ้อนทับและการสลับโทนสีอัตโนมัติ
1) อ่านโทนสีของระบบปฏิบัติการด้วย `useColorScheme()` เพื่อสร้างออบเจกต์ชุดสี `theme` ที่สลับค่าระหว่างโหมดสว่างและโหมดมืดตามรหัสสีที่โจทย์กำหนด แล้วนำไปผูกกับสไตล์พื้นหลังหน้าจอ พื้นหลังการ์ด และสีตัวอักษร
2) สร้างกรอบห่อหุ้มรูปโปรไฟล์ด้วย `<View>` ที่กำหนดสไตล์ `position` เป็น `'relative'` ภายในวางคอมโพเนนต์ `<Image>` จาก `expo-image` โดยระบุพร็อพส์ `placeholder` แบบ Blurhash และ `transition={500}` จากนั้นวาง `<View>` สำหรับจุดวงกลมสีเขียวไว้ในกรอบเดียวกันโดยกำหนด `position` เป็น `'absolute'` พร้อมระบุค่า `bottom` และ `right` เพื่อตรึงตำแหน่งไว้ที่มุมขวาล่างของรูปโปรไฟล์อย่างแม่นยำ
3) สร้างแถวปุ่มคำสั่งด่วนทั้ง 3 ปุ่มด้านล่างข้อมูลโปรไฟล์ โดยเรียกใช้ไอคอนจาก `@expo/vector-icons` ปรับสีไอคอนให้สอดคล้องกับโทนสีปัจจุบันของแอปพลิเคชัน

---

## 4. โค้ดเฉลยฉบับสมบูรณ์ (Complete Solution)

ผู้เรียนสามารถนำโค้ดเฉลยเต็มระบบชุดนี้ไปบันทึกทับในไฟล์หลักของแอปพลิเคชันเพื่อใช้ทดสอบ โดยสลับการตั้งค่าโหมดหน้าจอมือถือจำลอง (Simulator) ไปมาระหว่าง Light และ Dark Mode เพื่อตรวจผลลัพธ์

```tsx
import { useEffect } from 'react';
import { StyleSheet, Text, View, useColorScheme, Pressable, ScrollView, SafeAreaView } from 'react-native';
import { useFonts } from 'expo-font';
import * as SplashScreen from 'expo-splash-screen';
import { Image } from 'expo-image';
import { Feather, Ionicons } from '@expo/vector-icons';

// 1. ตรึงหน้า Splash Screen ไม่ให้หายไปกะทันหันก่อนดาวน์โหลดฟอนต์เสร็จ
SplashScreen.preventAutoHideAsync();

export default function App() {
  // 2. เรียกใช้งานระบบโหลดฟอนต์ไทยยอดนิยม (Prompt)
  const [fontsLoaded, error] = useFonts({
    'Prompt-Regular': require('../../assets/fonts/Prompt-Regular.ttf'),
    'Prompt-Bold': require('../../assets/fonts/Prompt-Bold.ttf'),
  });

  useEffect(() => {
    // 3. ทันทีที่โหลดฟอนต์พร้อม (หรือตรวจพบ Error) ให้ทำการซ่อน Splash Screen
    if (fontsLoaded || error) {
      SplashScreen.hideAsync();
    }
  }, [fontsLoaded, error]);

  // 4. หากฟอนต์ยังเรนเดอร์ไม่เสร็จสิ้น ให้รอชั่วขณะ
  if (!fontsLoaded && !error) {
    return null;
  }

  // 5. ดักจับเฉดสีธีมเครื่องปลายทางด้วย Hook
  const colorScheme = useColorScheme();
  const isDark = colorScheme === 'dark';

  // 6. กำหนดชุดคู่สีให้ปรับเปลี่ยนตามสเตตัสเครื่อง
  const theme = {
    background: isDark ? '#0f172a' : '#f8fafc',
    cardBackground: isDark ? '#1e293b' : '#ffffff',
    textPrimary: isDark ? '#ffffff' : '#0f172a',
    textSecondary: isDark ? '#94a3b8' : '#64748b',
    borderColor: isDark ? '#334155' : '#e2e8f0',
    primaryColor: '#38bdf8',
  };

  return (
    <SafeAreaView style={[styles.safeArea, { backgroundColor: theme.background }]}>
      <ScrollView contentContainerStyle={styles.scrollContainer}>
        {/* หัวข้อด้านบนสุด */}
        <View style={styles.header}>
          <Text style={[styles.headerTitle, { color: theme.textPrimary }]}>แดชบอร์ดส่วนตัว</Text>
          <Text style={[styles.headerSubtitle, { color: theme.textSecondary }]}>Premium Profile Card</Text>
        </View>

        {/* การ์ดโปรไฟล์หลัก */}
        <View style={[styles.profileCard, { backgroundColor: theme.cardBackground, borderColor: theme.borderColor }]}>
          
          {/* ส่วนกรอบตกแต่งรูปวงกลมด้วยสไตล์สัมบูรณ์ */}
          <View style={styles.avatarContainer}>
            <View style={styles.avatarWrapper}>
              <Image
                source="https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=400"
                placeholder={{ blurhash: 'LKN]~^%hS$of9G-pB%-;U_RPn%s:' }}
                style={styles.avatar}
                contentFit="cover"
                transition={500}
              />
              {/* สไตล์ Absolute วางทับมุมโปรไฟล์ด้านล่างขวา */}
              <View style={[styles.statusBadge, { borderColor: theme.cardBackground }]} />
            </View>
          </View>

          {/* รายละเอียดข้อความจำลองโปรไฟล์ */}
          <Text style={[styles.profileName, { color: theme.textPrimary }]}>ชนิดาภา รัตนพิมล</Text>
          <Text style={[styles.profileRole, { color: theme.primaryColor }]}>Lead UX/UI Designer</Text>
          <Text style={[styles.profileBio, { color: theme.textSecondary }]}>
            ชื่นชอบการออกแบบโมบายแอปพลิเคชันระดับพรีเมียม สนุกกับการพัฒนาอินเทอร์เฟซด้วยสไตล์อนิเมชันลื่นไหลและดีไซน์โหมดมืดแสนดึงดูดสายตา
          </Text>

          {/* แถบเส้นขีดคั่นกลางของการ์ด */}
          <View style={[styles.divider, { backgroundColor: theme.borderColor }]} />

          {/* สถิติตัวเลขย่อ */}
          <View style={styles.statsRow}>
            <View style={styles.statCol}>
              <Text style={[styles.statNumber, { color: theme.textPrimary }]}>48</Text>
              <Text style={[styles.statLabel, { color: theme.textSecondary }]}>โครงการ</Text>
            </View>
            <View style={styles.statCol}>
              <Text style={[styles.statNumber, { color: theme.textPrimary }]}>12.4K</Text>
              <Text style={[styles.statLabel, { color: theme.textSecondary }]}>ผู้ติดตาม</Text>
            </View>
            <View style={styles.statCol}>
              <Text style={[styles.statNumber, { color: theme.textPrimary }]}>150</Text>
              <Text style={[styles.statLabel, { color: theme.textSecondary }]}>รีวิวดีเยี่ยม</Text>
            </View>
          </View>
        </View>

        {/* เมนูการ์ดคำสั่งปุ่มสัมผัส (Action Grid) */}
        <View style={styles.actionGrid}>
          <Pressable style={[styles.actionCard, { backgroundColor: theme.cardBackground, borderColor: theme.borderColor }]}>
            <View style={[styles.iconCircle, { backgroundColor: '#e0f2fe' }]}>
              <Feather name="mail" size={20} color="#0284c7" />
            </View>
            <Text style={[styles.actionLabel, { color: theme.textPrimary }]}>ส่งอีเมล</Text>
          </Pressable>

          <Pressable style={[styles.actionCard, { backgroundColor: theme.cardBackground, borderColor: theme.borderColor }]}>
            <View style={[styles.iconCircle, { backgroundColor: '#f0fdf4' }]}>
              <Ionicons name="chatbubble-ellipses-outline" size={20} color="#16a34a" />
            </View>
            <Text style={[styles.actionLabel, { color: theme.textPrimary }]}>ส่งข้อความ</Text>
          </Pressable>

          <Pressable style={[styles.actionCard, { backgroundColor: theme.cardBackground, borderColor: theme.borderColor }]}>
            <View style={[styles.iconCircle, { backgroundColor: '#fdf2f8' }]}>
              <Feather name="share-2" size={20} color="#db2777" />
            </View>
            <Text style={[styles.actionLabel, { color: theme.textPrimary }]}>แชร์ข้อมูล</Text>
          </Pressable>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safeArea: {
    flex: 1,
  },
  scrollContainer: {
    padding: 24,
  },
  header: {
    marginBottom: 24,
    alignItems: 'center',
  },
  headerTitle: {
    fontSize: 24,
    fontFamily: 'Prompt-Bold',
  },
  headerSubtitle: {
    fontSize: 14,
    fontFamily: 'Prompt-Regular',
    marginTop: 4,
  },
  profileCard: {
    borderRadius: 24,
    padding: 24,
    alignItems: 'center',
    borderWidth: 1,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.1,
    shadowRadius: 10,
    elevation: 5,
  },
  avatarContainer: {
    marginBottom: 16,
  },
  avatarWrapper: {
    position: 'relative', // วางเพื่อรองรับพิกัด Absolute ของ Badge ลูก
  },
  avatar: {
    width: 100,
    height: 100,
    borderRadius: 50,
    backgroundColor: '#cbd5e1',
  },
  statusBadge: {
    position: 'absolute', // หลุดออกจากโฟลว์เพื่อทับซ้อนมุมโปรไฟล์
    bottom: 2,
    right: 2,
    width: 22,
    height: 22,
    borderRadius: 11,
    backgroundColor: '#22c55e', // สีเขียวนีออนบอกสถานะ Online
    borderWidth: 3,            // เติมขอบตัดเพื่อป้องกันการกลืนสี
  },
  profileName: {
    fontSize: 20,
    fontFamily: 'Prompt-Bold',
    marginBottom: 4,
  },
  profileRole: {
    fontSize: 14,
    fontFamily: 'Prompt-Bold',
    marginBottom: 16,
  },
  profileBio: {
    fontSize: 14,
    fontFamily: 'Prompt-Regular',
    textAlign: 'center',
    lineHeight: 22,
    marginBottom: 20,
  },
  divider: {
    height: 1,
    width: '100%',
    marginBottom: 20,
  },
  statsRow: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    width: '100%',
  },
  statCol: {
    alignItems: 'center',
  },
  statNumber: {
    fontSize: 18,
    fontFamily: 'Prompt-Bold',
  },
  statLabel: {
    fontSize: 12,
    fontFamily: 'Prompt-Regular',
    marginTop: 2,
  },
  actionGrid: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginTop: 20,
  },
  actionCard: {
    flex: 1,
    marginHorizontal: 4,
    borderRadius: 16,
    paddingVertical: 16,
    alignItems: 'center',
    borderWidth: 1,
  },
  iconCircle: {
    width: 44,
    height: 44,
    borderRadius: 22,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 8,
  },
  actionLabel: {
    fontSize: 13,
    fontFamily: 'Prompt-Regular',
  },
});
```

---

← [ย้อนกลับแบบทดสอบ 03-quiz.md](./03-quiz.md) | [กลับหน้าสารบัญหลัก (Course Index)](../README.md) | [ศึกษาบทเรียนถัดไป บทที่ 8](../chapter-08-storage-api/) →
