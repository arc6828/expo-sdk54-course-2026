# บทที่ 7 การตกแต่งอินเทอร์เฟซ ไอคอน และรูปภาพประสิทธิภาพสูง (Content)

การพัฒนาส่วนติดต่อผู้ใช้ในแอปพลิเคชันเคลื่อนที่ยุคใหม่ไม่ได้มุ่งเน้นเพียงความครบถ้วนของฟังก์ชันการทำงานเท่านั้น แต่ยังให้ความสำคัญกับความลื่นไหลในการแสดงผล ความกลมกลืนของอัตลักษณ์ทางการออกแบบ และประสิทธิภาพของการจัดการสื่อประสม บทเรียนนี้นำเสนอหลักการจัดวางองค์ประกอบขั้นสูงด้วยระบบพิกัดสัมพัทธ์และสัมบูรณ์ การผสานแบบอักษรพิเศษผ่านไลบรารี `expo-font` การเรียกใช้ชุดไอคอนเวกเตอร์ด้วย `@expo/vector-icons` ตลอดจนการจัดการรูปภาพประสิทธิภาพสูงด้วย `expo-image` และการปรับชุดสีตามโหมดมืดของระบบปฏิบัติการ

---

## 7.1 ระบบพิกัดตำแหน่งสัมพัทธ์และสัมบูรณ์ (Relative and Absolute Positioning)

ในการจัดองค์ประกอบหน้าจอบน React Native ค่าเริ่มต้นของพร็อพส์ `position` จะถูกกำหนดเป็น `'relative'` หรือพิกัดตำแหน่งสัมพัทธ์ ซึ่งจัดวางองค์ประกอบเรียงต่อกันตามทิศทางของระบบ Flexbox (React Native, 2024) อย่างไรก็ตาม สำหรับการออกแบบส่วนติดต่อผู้ใช้ยุคใหม่ที่ต้องการวางองค์ประกอบซ้อนทับกัน เช่น การแสดงตัวเลขแจ้งเตือน (Notification Badge) ทับบนมุมไอคอน หรือการตรึงปุ่มลอยตัว (Floating Action Button) ไว้ที่มุมขวาล่างของหน้าจอ นักพัฒนาจำเป็นต้องประยุกต์ใช้ค่า `'absolute'` หรือพิกัดตำแหน่งสัมบูรณ์เข้ามาร่วมจัดการ

### ข้อแตกต่างและการประยุกต์ใช้งาน

การกำหนดค่าพิกัดตำแหน่งแบบ `'relative'` ซึ่งเป็นค่าปริยายของระบบจะทำให้คอมโพเนนต์จัดวางพื้นที่และขยับตำแหน่งโดยอ้างอิงจากจุดที่ควรอยู่ตามลำดับปกติในระบบเลย์เอาต์ โดยยังคงครอบครองพื้นที่ของตนเองไว้และไม่ยอมให้องค์ประกอบอื่นขยับเข้ามาเบียดทับ ในทางตรงกันข้าม การกำหนดค่าเป็น `'absolute'` จะดึงคอมโพเนนต์ดังกล่าวหลุดออกจากระเบียบการจัดแถวของ Flexbox ทันที โดยสามารถระบุระยะห่างผ่านคุณสมบัติ `top`, `bottom`, `left` และ `right` สัมพันธ์กับขอบเขตของคอนเทนเนอร์แม่ลำดับแรกสุดที่ทำหน้าที่เป็นจุดอ้างอิงพิกัด ซึ่งโดยทั่วไปคอนเทนเนอร์แม่จะมีค่าเป็น `position: 'relative'` ตามตัวอย่างโครงสร้างโค้ดต่อไปนี้

```tsx
import { StyleSheet, View, Text } from 'react-native';
import { Ionicons } from '@expo/vector-icons';

export default function BadgeExample() {
  return (
    <View style={styles.container}>
      {/* 1. ปุ่มกระดิ่งแจ้งเตือน */}
      <View style={styles.iconButton}>
        <Ionicons name="notifications" size={32} color="#ffffff" />
        
        {/* 2. ตัวเลขสีแดงแจ้งเตือนวางทับซ้อนมุมขวาบน */}
        <View style={styles.badge}>
          <Text style={styles.badgeText}>3</Text>
        </View>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#0f172a',
  },
  iconButton: {
    width: 60,
    height: 60,
    borderRadius: 30,
    backgroundColor: '#1e293b',
    justifyContent: 'center',
    alignItems: 'center',
    position: 'relative', // เป็นหลักแหล่งพิกัดอ้างอิงให้ลูกสะกดตำแหน่ง
    borderWidth: 1,
    borderColor: '#334155',
  },
  badge: {
    position: 'absolute', // หลุดออกจากโฟลว์เพื่อทับซ้อนอิสระ
    top: -4,              // ดันขึ้นไปด้านบน 4px เหนือขอบกระดิ่ง
    right: -4,            // ขยับเยื้องขวา 4px เลยขอบกระดิ่ง
    backgroundColor: '#ef4444', // สีแดงเตือนภัย
    minWidth: 20,
    height: 20,
    borderRadius: 10,
    justifyContent: 'center',
    alignItems: 'center',
    paddingHorizontal: 4,
  },
  badgeText: {
    color: '#ffffff',
    fontSize: 12,
    fontWeight: 'bold',
  },
});
```

---

## 7.2 การใช้งาน Custom Fonts ด้วย expo-font

แบบอักษรมาตรฐานของระบบปฏิบัติการ (System Fonts) มักขาดเอกลักษณ์เฉพาะตัวในการสื่อสารภาพลักษณ์ของแบรนด์ โครงการที่พัฒนาด้วย Expo SDK 54 จึงสนับสนุนการนำเข้าชุดแบบอักษรจากภายนอกมาติดตั้งใช้งานในระดับเนทีฟอย่างมีประสิทธิภาพผ่านไลบรารี `expo-font` (Expo, 2024) โดยทำงานประสานร่วมกับระบบจัดการหน้าจอเริ่มต้น (Splash Screen) เพื่อป้องกันปัญหาข้อความกะพริบหรือเปลี่ยนรูปร่างกะทันหันระหว่างรอดาวน์โหลดทรัพยากร (Flash of Unstyled Text)

### การดาวน์โหลดและติดตั้งคอมโพเนนต์

ขั้นตอนแรกของการเตรียมสภาพแวดล้อมคือการติดตั้งไลบรารีสำหรับจัดการแบบอักษรและควบคุมหน้าจอเริ่มต้นผ่านคำสั่งต่อไปนี้

```bash
npx expo install expo-font expo-splash-screen
```

### การเขียนโค้ดผูกฟอนต์และหน่วงเวลา Splash Screen

นักพัฒนาต้องสั่งระงับไม่ให้หน้าจอ Splash Screen ปิดตัวลงอัตโนมัติก่อนที่ไฟล์แบบอักษรจะถูกโหลดเข้าสู่หน่วยความจำหลักของอุปกรณ์จนเสร็จสมบูรณ์ โดยเรียกใช้ฟังก์ชัน `SplashScreen.preventAutoHideAsync()` ที่ระดับนอกคอมโพเนนต์ และสั่งซ่อนหน้าจอเริ่มต้นด้วย `SplashScreen.hideAsync()` ภายใน `useEffect` เมื่อสถานะการโหลดพร้อมใช้งานหรือตรวจพบข้อผิดพลาดในการอ่านไฟล์ ดังแสดงในตัวอย่างโค้ด

```tsx
import { useEffect } from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { useFonts } from 'expo-font';
import * as SplashScreen from 'expo-splash-screen';

// 1. ตรึงภาพ Splash Screen ไว้ไม่ให้หน้าจอดับลงก่อนการโหลด
SplashScreen.preventAutoHideAsync();

export default function FontLoaderApp() {
  // 2. เรียกใช้ useFonts โหลดแบบอักษรพิเศษจากโฟลเดอร์ assets
  const [fontsLoaded, error] = useFonts({
    'Prompt-Regular': require('../../assets/fonts/Prompt-Regular.ttf'),
    'Prompt-Bold': require('../../assets/fonts/Prompt-Bold.ttf'),
  });

  useEffect(() => {
    // 3. เมื่อดาวน์โหลดเสร็จสมบูรณ์หรือมีข้อผิดพลาด ให้ทำการซ่อน Splash Screen
    if (fontsLoaded || error) {
      SplashScreen.hideAsync();
    }
  }, [fontsLoaded, error]);

  // 4. หากฟอนต์ยังไม่พร้อมและไม่พบข้อผิดพลาด ให้คืนค่าว่างเปล่า (null) เพื่อป้องกันการเรนเดอร์พัง
  if (!fontsLoaded && !error) {
    return null;
  }

  return (
    <View style={styles.container}>
      <Text style={styles.textRegular}>สวัสดีภาษาไทยด้วยแบบอักษร Prompt (Regular)</Text>
      <Text style={styles.textBold}>หัวข้อสำคัญด้วย Prompt (Bold)</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 24,
    backgroundColor: '#0f172a',
  },
  textRegular: {
    fontFamily: 'Prompt-Regular', // อ้างอิงตรงตามชื่อคีย์ที่ลงทะเบียนใน useFonts
    fontSize: 18,
    color: '#cbd5e1',
    marginBottom: 12,
  },
  textBold: {
    fontFamily: 'Prompt-Bold',
    fontSize: 24,
    color: '#ffffff',
  },
});
```

---

## 7.3 การใช้งานระบบเวกเตอร์ไอคอนด้วย @expo/vector-icons

ไลบรารี `@expo/vector-icons` (Expo, 2024) ถูกติดตั้งมาพร้อมใช้งานทันทีในโครงการแม่แบบมาตรฐานของ Expo เพื่อช่วยลดภาระการแนบไฟล์รูปภาพบิตแมปประเภท PNG สำหรับทำสัญลักษณ์ปุ่มกด ซึ่งมักส่งผลให้ขนาดไฟล์ติดตั้งของแอปพลิเคชันเพิ่มขึ้นโดยไม่จำเป็น ทั้งนี้ ไลบรารีดังกล่าวได้รวบรวมชุดไอคอนเวกเตอร์มาตรฐานสากลไว้อย่างครบครัน ไม่ว่าจะเป็น Ionicons, AntDesign, FontAwesome, MaterialIcons, Feather และ Octicons ซึ่งสามารถย่อขยายขนาดและเปลี่ยนค่าสีผ่านพร็อพส์ได้โดยไม่สูญเสียความคมชัด

### เครื่องมือสำหรับค้นหาไอคอนอย่างเป็นทางการ

ผู้พัฒนาสามารถสืบค้นรูปแบบสัญลักษณ์และตรวจสอบรายชื่อคีย์ไอคอนที่ถูกต้องได้จากคลังข้อมูลอย่างเป็นทางการของ Expo บนเว็บไซต์ `icons.expo.fyi` ซึ่งแสดงทั้งตัวอย่างภาพสัญลักษณ์ ตระกูลชุดไอคอน และคำสั่งนำเข้าโมดูลที่พร้อมนำไปใช้งานทันที

### ตัวอย่างการประยุกต์ใช้งาน

```tsx
import { View, StyleSheet, TouchableOpacity, Text } from 'react-native';
import { Ionicons, Feather } from '@expo/vector-icons';

export default function MenuGrid() {
  return (
    <View style={styles.grid}>
      {/* การใช้งาน Ionicons สำหรับปุ่มตั้งค่า */}
      <TouchableOpacity style={styles.card}>
        <Ionicons name="settings-outline" size={28} color="#38bdf8" />
        <Text style={styles.label}>ตั้งค่าระบบ</Text>
      </TouchableOpacity>

      {/* การใช้งาน Feather สำหรับปุ่มแผนที่ */}
      <TouchableOpacity style={styles.card}>
        <Feather name="map-pin" size={28} color="#f43f5e" />
        <Text style={styles.label}>สถานที่</Text>
      </TouchableOpacity>
    </View>
  );
}

const styles = StyleSheet.create({
  grid: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    padding: 20,
    backgroundColor: '#0f172a',
  },
  card: {
    backgroundColor: '#1e293b',
    padding: 16,
    borderRadius: 12,
    alignItems: 'center',
    width: '40%',
    borderWidth: 1,
    borderColor: '#334155',
  },
  label: {
    color: '#ffffff',
    marginTop: 8,
    fontSize: 14,
  },
});
```

---

## 7.4 การจัดการรูปภาพประสิทธิภาพสูงด้วย expo-image

คอมโพเนนต์ `Image` ดั้งเดิมของ React Native มีข้อจำกัดสำคัญหลายประการเมื่อต้องประมวลผลรูปภาพจากเครือข่ายจำนวนมาก เช่น อาการภาพกะพริบขณะอัปเดตสถานะ การขาดกลไกบันทึกแคชภาพลงหน่วยเก็บข้อมูลถาวรระดับเนทีฟ (Native Disk Caching) ที่ทำให้สิ้นเปลืองปริมาณข้อมูลเครือข่าย ตลอดจนปัญหาหน่วยความจำตึงตัวและหน้าจอค้างชั่วขณะเมื่อเปิดแสดงภาพความละเอียดสูงบนอุปกรณ์พกพาระดับเริ่มต้น เพื่อแก้ไขข้อจำกัดดังกล่าว Expo จึงพัฒนาไลบรารี `expo-image` (Expo, 2024) ขึ้นมาโดยขับเคลื่อนด้วยเอนจินจัดการภาพระดับเนทีฟประสิทธิภาพสูง ได้แก่ SDWebImage บนระบบ iOS และ Glide บนระบบ Android

### ความสำคัญของ expo-image

การใช้งาน `expo-image` มอบข้อได้เปรียบเชิงสถาปัตยกรรมที่สำคัญทั้งในด้านระบบจัดเก็บแคชลงสื่อบันทึกข้อมูลของเครื่องโดยอัตโนมัติซึ่งช่วยให้การเปิดดูภาพซ้ำไม่ต้องดาวน์โหลดผ่านเครือข่ายใหม่ และด้านความเร็วในการถอดรหัสภาพที่ช่วยป้องกันอาการกระตุกขณะผู้ใช้เลื่อนดูรายการข้อมูลยาว ๆ นอกจากนี้ยังออกแบบพร็อพส์การจัดสัดส่วนภาพให้สอดคล้องกับมาตรฐานเว็บยุคใหม่ผ่านคุณสมบัติ `contentFit` ที่เทียบเท่ากับ CSS `object-fit` พร้อมทั้งรองรับรูปแบบไฟล์ภาพสมัยใหม่อย่างครบถ้วน ทั้ง WebP, APNG, GIF และไฟล์บีบอัดประสิทธิภาพสูงอย่าง AVIF โดยผู้พัฒนาสามารถติดตั้งไลบรารีเข้าสู่โครงการได้ด้วยคำสั่งต่อไปนี้

```bash
npx expo install expo-image
```

---

## 7.5 การใช้งาน Blurhash Placeholder และ Transition

กลยุทธ์สำคัญสองประการที่ช่วยยกระดับคุณภาพการแสดงผลส่วนติดต่อผู้ใช้ให้มีความเป็นมืออาชีพ คือการบริหารจัดการช่วงเวลาระหว่างที่รูปภาพหลักกำลังอยู่ระหว่างการดาวน์โหลดผ่านเครือข่ายให้ไร้รอยต่อ

### 1) ระบบจำลองภาพแบบเลือนลาง (Blurhash Placeholder)

เทคโนโลยี Blurhash คืออัลกอริทึมการเข้ารหัสภาพถ่ายขนาดใหญ่ให้กลายเป็นสตริงข้อความขนาดสั้น เช่น `L6PZUpUR00-y_4V[00aeY5g2o1of` ซึ่งไลบรารีสามารถถอดรหัสและวาดแสดงผลเป็นพื้นหลังไล่เฉดสีแบบเลือนลางที่สอดคล้องกับโทนสีของภาพจริงได้ทันทีในระดับเสี้ยววินาทีโดยไม่ต้องรอการตอบกลับจากเครือข่าย จึงช่วยลดความรู้สึกว่างเปล่าบนหน้าจอได้ดีกว่าการแสดงสัญลักษณ์หมุนโหลดแบบดั้งเดิม

### 2) เอฟเฟกต์ Fade-in Transition

เมื่อระบบดาวน์โหลดไฟล์ภาพต้นฉบับจากเซิร์ฟเวอร์เสร็จสมบูรณ์ คอมโพเนนต์ `expo-image` จะดำเนินการเปลี่ยนผ่านจากภาพตัวอย่างแบบเลือนลางเข้าสู่ภาพจริงอย่างนุ่มนวลผ่านแอนิเมชันปรับระดับความทึบแสงตามระยะเวลาที่กำหนดในพร็อพส์ `transition` ช่วยขจัดปัญหาการสลับภาพแบบกะทันหันที่รบกวนสายตาผู้ใช้งาน

```tsx
import { View, StyleSheet, Text } from 'react-native';
import { Image } from 'expo-image';

// ตัวอย่างสตริง Blurhash จำลองเฉดสีเพื่อรอโหลด
const sampleBlurhash = 'L6PZUpUR00-y_4V[00aeY5g2o1of';

export default function HighPerformanceImage() {
  return (
    <View style={styles.container}>
      <Text style={styles.header}>ตัวอย่างการแสดงผลรูปภาพผ่าน expo-image</Text>
      
      <Image
        style={styles.image}
        source="https://picsum.photos/id/237/800/600"
        placeholder={{ blurhash: sampleBlurhash }} // แสดงภาพพรีวิวเบลอตามรหัสชุดข้อความทันที
        contentFit="cover" // เทียบเท่า object-fit: cover ในระบบ CSS
        transition={600}   // เล่นเอฟเฟกต์เฟดภาพจริง 0.6 วินาทีเพื่อความนุ่มนวล
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#0f172a',
  },
  header: {
    color: '#94a3b8',
    marginBottom: 16,
    fontSize: 15,
  },
  image: {
    width: 300,
    height: 200,
    borderRadius: 16,
  },
});
```

---

## 7.6 การรองรับโหมดมืด (Dark Mode / Theme Support) ด้วย useColorScheme

ระบบปฏิบัติการบนสมาร์ทโฟนยุคปัจจุบันเปิดโอกาสให้ผู้ใช้งานเลือกปรับโทนสีการแสดงผลเป็นโหมดมืด (Dark Mode) เพื่อถนอมสายตาในสภาวะแสงน้อยและช่วยประหยัดพลังงานแบตเตอรี่บนหน้าจอประเภท OLED สำหรับการพัฒนาแอปพลิเคชันด้วย React Native นักพัฒนาสามารถอ่านค่าสถานะโทนสีของระบบปฏิบัติการได้โดยตรงแบบเรียลไทม์ผ่าน `useColorScheme` Hook จากแพ็กเกจหลัก `react-native`

### การประกาศตัวแปรสีและผูกใช้ในสไตล์

เมื่อระบบตรวจพบการเปลี่ยนแปลงโหมดสีของอุปกรณ์ คอมโพเนนต์จะประมวลผลการเรนเดอร์ใหม่และสลับชุดออบเจกต์สไตล์ชีทให้สอดคล้องกับโทนสีสว่างหรือมืดอย่างไดนามิกดังตัวอย่างต่อไปนี้

```tsx
import { StyleSheet, Text, View, useColorScheme } from 'react-native';

export default function DynamicThemeScreen() {
  // 1. เรียกรับค่าสถานะโหมดระบบปฏิบัติการ ('light' หรือ 'dark')
  const colorScheme = useColorScheme();
  
  // 2. ตรวจเช็คเพื่อกำหนดธีมสีแบบ Dynamic
  const isDarkMode = colorScheme === 'dark';

  return (
    // 3. กำหนดสไตล์โดยสลับ Object สไตล์ตามสถานะ
    <View style={[styles.container, isDarkMode ? styles.darkContainer : styles.lightContainer]}>
      <Text style={[styles.title, isDarkMode ? styles.darkText : styles.lightText]}>
        {isDarkMode ? '🌙 ระบบของคุณเปิดโหมดมืดอยู่' : '☀️ ระบบของคุณเปิดโหมดสว่างอยู่'}
      </Text>
      <Text style={[styles.subtitle, isDarkMode ? styles.darkSub : styles.lightSub]}>
        สไตล์และโทนสีของแอปตัวนี้จะขยับสับเปลี่ยนตามค่าหน้าจอหลักของสมาร์ทโฟน
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 24,
  },
  // ธีมสีพื้นหลังสว่าง/มืด
  lightContainer: {
    backgroundColor: '#f8fafc',
  },
  darkContainer: {
    backgroundColor: '#0f172a',
  },
  title: {
    fontSize: 22,
    fontWeight: 'bold',
    marginBottom: 10,
    textAlign: 'center',
  },
  subtitle: {
    fontSize: 15,
    textAlign: 'center',
    lineHeight: 22,
  },
  // ธีมตัวหนังสือ
  lightText: {
    color: '#0f172a',
  },
  darkText: {
    color: '#ffffff',
  },
  lightSub: {
    color: '#64748b',
  },
  darkSub: {
    color: '#94a3b8',
  },
});
```

## 7.7 สรุปท้ายบทเรียน

การจัดวางส่วนติดต่อผู้ใช้ใน React Native อาศัยคุณสมบัติ `position` ในการกำหนดระบบพิกัด โดยมีค่า `relative` เป็นค่าเริ่มต้นที่จัดเรียงวัตถุตามลำดับของ Flexbox พร้อมคงพื้นที่ของตนเองไว้ และมีค่า `absolute` สำหรับแยกวัตถุออกจากโฟลว์ปกติเพื่อระบุตำแหน่งผ่าน `top`, `bottom`, `left` และ `right` สัมพันธ์กับขอบเขตของคอนเทนเนอร์แม่ที่ทำหน้าที่เป็นจุดอ้างอิง ช่วยให้นักพัฒนาสามารถสร้างป้ายแจ้งเตือนซ้อนทับหรือปุ่มคำสั่งลอยตัวได้อย่างอิสระ

ในด้านอัตลักษณ์ทางสายตา การนำเข้าและแสดงผลแบบอักษรเฉพาะของแบรนด์สามารถดำเนินการผ่านไลบรารี `expo-font` ควบคู่กับ `expo-splash-screen` โดยต้องควบคุมให้ระบบตรึงหน้าจอเริ่มต้นค้างไว้ระหว่างที่ฟังก์ชัน `useFonts` กำลังโหลดไฟล์แบบอักษรเข้าสู่หน่วยความจำ เพื่อป้องกันปัญหาการแสดงผลข้อความผิดเพี้ยนหรือเกิดอาการกะพริบเปลี่ยนรูปอักษรหลังจากเข้าสู่หน้าจอหลัก ขณะเดียวกัน การใช้เวกเตอร์ไอคอนจากไลบรารี `@expo/vector-icons` (Expo, 2024) ช่วยลดขนาดไฟล์ติดตั้งและรักษาความคมชัดในทุกระดับความละเอียดหน้าจอ โดยสามารถสืบค้นชื่อไอคอนมาตรฐานจากคลังข้อมูล `icons.expo.fyi` มาปรับแต่งขนาดและสีสันได้อย่างยืดหยุ่น

สำหรับการจัดการสื่อภาพประสิทธิภาพสูง ไลบรารี `expo-image` ได้เข้ามาทดแทนคอมโพเนนต์ดั้งเดิมด้วยการขับเคลื่อนผ่านเอนจินระดับเนทีฟอย่าง Glide และ SDWebImage ที่จัดเก็บแคชภาพลงหน่วยความจำถาวรของอุปกรณ์โดยอัตโนมัติ พร้อมยกระดับประสบการณ์ผู้ใช้งานระหว่างรอโหลดภาพผ่านรหัสจำลองเฉดสี Blurhash และแอนิเมชันเปลี่ยนผ่านภาพอย่างนุ่มนวลในพร็อพส์ `transition` นอกจากนี้ การผสาน `useColorScheme` Hook จาก `react-native` ยังช่วยให้แอปพลิเคชันตรวจสอบค่าโทนสีสว่างหรือมืดของระบบปฏิบัติการและสลับชุดสีในสไตล์ชีทได้อย่างกลมกลืนตามการตั้งค่าของผู้ใช้งาน

---

## 7.8 แหล่งข้อมูลอ้างอิงและศึกษาเพิ่มเติม (References)

* Expo. (2024). *Expo Image*. จาก https://docs.expo.dev/versions/v54.0.0/sdk/image/
* Expo. (2024). *Icons*. จาก https://docs.expo.dev/versions/v54.0.0/guides/icons/
* Expo. (2024). *Use custom fonts*. จาก https://docs.expo.dev/versions/v54.0.0/develop/user-interface/fonts/
* React Native. (2024). *Style*. จาก https://reactnative.dev/docs/style

---

← [ย้อนกลับแผนการสอน 01-lesson-plan.md](./01-lesson-plan.md) | [กลับหน้าสารบัญหลัก (Course Index)](../README.md) | [ทำแบบทดสอบถัดไป 03-quiz.md](./03-quiz.md) →
