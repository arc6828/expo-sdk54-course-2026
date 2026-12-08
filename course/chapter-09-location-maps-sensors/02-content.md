# บทที่ 9 พิกัดตำแหน่ง แผนที่ และเซนเซอร์อุปกรณ์ (Content)

การพัฒนาแอปพลิเคชันเคลื่อนที่ให้สามารถรับรู้และตอบสนองต่อสภาพแวดล้อมทางกายภาพจำเป็นต้องอาศัยการเชื่อมโยงกับระบบระบุพิกัดผ่านดาวเทียม การแสดงผลแผนที่เชิงภูมิศาสตร์ และการประมวลผลสัญญาณจากเซนเซอร์ภายในอุปกรณ์ บทเรียนนี้นำเสนอสถาปัตยกรรมการจัดการสิทธิ์การเข้าถึงตำแหน่งขณะทำงาน การดึงค่าละติจูดและลองจิจูดรวมถึงการแปลงพิกัดเป็นที่อยู่จริงผ่านไลบรารี `expo-location` การเรนเดอร์แผนที่โต้ตอบด้วย `react-native-maps` ตลอดจนการอ่านค่าความเร่งจากเซนเซอร์ Accelerometer ด้วย `expo-sensors` และการคืนค่าทรัพยากรอย่างปลอดภัย

---

## 9.1 ระบบสิทธิ์การเข้าถึงอุปกรณ์ (Runtime Permissions)

ในการเข้าถึงทรัพยากรฮาร์ดแวร์ที่เกี่ยวข้องกับความปลอดภัยและข้อมูลส่วนบุคคลของผู้ใช้งาน เช่น พิกัดตำแหน่งทางภูมิศาสตร์จากสัญญาณ GPS ระบบปฏิบัติการทั้ง iOS และ Android บังคับใช้กลไกสิทธิ์การเข้าถึงขณะทำงาน (Runtime Permissions) ซึ่งกำหนดให้แอปพลิเคชันไม่สามารถอ่านข้อมูลพิกัดได้ทันทีเมื่อเปิดใช้งาน แต่ต้องแสดงหน้าต่างขออนุมัติสิทธิ์ (Permission Request Dialog) เพื่อให้ผู้ใช้งานตัดสินใจอนุญาตเสียก่อน

### ประเภทของสิทธิ์เข้าถึงพิกัดตำแหน่ง (Location Permission Types)

1) สิทธิ์เข้าถึงตำแหน่งเบื้องหน้า (Foreground Location) อนุญาตให้แอปพลิเคชันอ่านข้อมูลพิกัด GPS เฉพาะในขณะที่ผู้ใช้งานกำลังเปิดหน้าจอแอปพลิเคชันทำงานอยู่เท่านั้น ซึ่งถือเป็นระดับสิทธิ์มาตรฐานที่ใช้งานเป็นหลักในแอปพลิเคชันทั่วไป
2) สิทธิ์เข้าถึงตำแหน่งเบื้องหลัง (Background Location) อนุญาตให้แอปพลิเคชันติดตามข้อมูลพิกัด GPS อย่างต่อเนื่องแม้ผู้ใช้งานจะสลับไปใช้แอปพลิเคชันอื่นหรือพับหน้าจอลงไปแล้ว โดยต้องผ่านการอนุมัติสิทธิ์เบื้องหน้ามาก่อนและต้องผ่านเกณฑ์การตรวจสอบด้านความเป็นส่วนตัวเพิ่มเติมจากผู้ให้บริการร้านค้าแอปพลิเคชัน

สำหรับสภาพแวดล้อมของ Expo SDK 54 การร้องขอและตรวจสอบสิทธิ์จะดำเนินการผ่านฟังก์ชันแบบไม่ประสานเวลาที่ส่งคืนค่าเป็นออบเจกต์ซึ่งมีพร็อพส์ `status` บ่งชี้ผลการพิจารณาสามสถานะ ได้แก่ สถานะ `'granted'` ซึ่งหมายถึงได้รับอนุมัติสิทธิ์เรียบร้อยและสามารถอ่านข้อมูลจากฮาร์ดแวร์ได้ทันที สถานะ `'denied'` ซึ่งหมายถึงผู้ใช้ปฏิเสธการให้สิทธิ์จึงไม่สามารถเข้าถึงข้อมูลพิกัดได้ และสถานะ `'undetermined'` ซึ่งหมายถึงแอปพลิเคชันยังไม่เคยส่งคำขอสิทธิ์ดังกล่าวมาก่อนในการเปิดใช้งานครั้งแรก

---

## 9.2 การเข้าถึงพิกัดตำแหน่งอุปกรณ์ด้วย expo-location

การดึงข้อมูลพิกัดละติจูดและลองจิจูดจากโมดูลระบุตำแหน่งระดับเนทีฟสามารถดำเนินการผ่านไลบรารีทางการของ Expo คือ `expo-location` (Expo, 2024) ซึ่งรองรับทั้งการอ่านพิกัดปัจจุบันแบบครั้งเดียวและการติดตามตำแหน่งแบบต่อเนื่อง

### การติดตั้งไลบรารี

ผู้พัฒนาสามารถติดตั้งแพ็กเกจเข้าสู่โครงการด้วยคำสั่งมาตรฐานของ Expo ดังนี้

```bash
npx expo install expo-location
```

### การตั้งค่าขออนุญาตใน `app.json` สำหรับ Android และ iOS

ก่อนเรียกใช้งานโมดูลระบุตำแหน่ง นักพัฒนาต้องกำหนดข้อความชี้แจงวัตถุประสงค์การใช้สิทธิ์ลงในส่วน `plugins` ของไฟล์กำหนดค่า `app.json` เพื่อให้ระบบปฏิบัติการนำไปแสดงบนกล่องข้อความขออนุญาตดังนี้

```json
{
  "expo": {
    "plugins": [
      [
        "expo-location",
        {
          "locationAlwaysPermission": "อนุญาตให้แอปเข้าถึงตำแหน่งของคุณได้ตลอดเวลาเพื่อซิงก์แผนที่",
          "locationWhenInUsePermission": "อนุญาตให้เข้าถึงตำแหน่งในขณะเปิดใช้งานแอปเพื่อปักหมุดพิกัด"
        }
      ]
    ]
  }
}
```

### การเขียนโค้ดดึงตำแหน่ง GPS ล่าสุด

ตัวอย่างต่อไปนี้แสดงขั้นตอนการขออนุมัติสิทธิ์ระดับเบื้องหน้าด้วย `requestForegroundPermissionsAsync()` และเมื่อได้รับอนุญาตจึงเรียกใช้ `getCurrentPositionAsync()` เพื่ออ่านค่าพิกัดปัจจุบันมาแสดงผลบนหน้าจอ

```tsx
import React, { useState, useEffect } from 'react';
import { StyleSheet, Text, View, ActivityIndicator } from 'react-native';
import * as Location from 'expo-location';

export default function CurrentLocationApp() {
  const [location, setLocation] = useState<Location.LocationObject | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  useEffect(() => {
    const requestLocation = async () => {
      // 1. ส่งคำขออนุมัติสิทธิ์เข้าถึงพิกัดตำแหน่งเบื้องหน้า (Foreground)
      let { status } = await Location.requestForegroundPermissionsAsync();
      if (status !== 'granted') {
        setErrorMsg('การเข้าถึงตำแหน่งของคุณถูกปฏิเสธ');
        return;
      }

      // 2. เมื่อได้รับอนุญาต ให้ทำการดึงพิกัดตำแหน่งละติจูดลองจิจูดปัจจุบัน
      let currentLocation = await Location.getCurrentPositionAsync({});
      setLocation(currentLocation);
    };

    requestLocation();
  }, []);

  return (
    <View style={styles.container}>
      {errorMsg ? (
        <Text style={styles.errorText}>{errorMsg}</Text>
      ) : location ? (
        <View>
          <Text style={styles.text}>Latitude: {location.coords.latitude}</Text>
          <Text style={styles.text}>Longitude: {location.coords.longitude}</Text>
          <Text style={styles.subText}>ระดับความแม่นยำ: {location.coords.accuracy} เมตร</Text>
        </View>
      ) : (
        <ActivityIndicator size="large" color="#38bdf8" />
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, justifyContent: 'center', alignItems: 'center', backgroundColor: '#0f172a' },
  text: { fontSize: 18, color: '#ffffff', fontWeight: 'bold', marginBottom: 8 },
  subText: { fontSize: 13, color: '#94a3b8' },
  errorText: { color: '#ef4444', fontSize: 15 },
});
```

---

## 9.3 การแปลงพิกัดกลับเป็นที่อยู่ (Reverse Geocoding)

ข้อมูลพิกัดละติจูดและลองจิจูดในรูปตัวเลขทศนิยม เช่น `13.7367` และ `100.5231` เป็นรูปแบบข้อมูลที่ยากต่อการตีความสำหรับผู้ใช้งานทั่วไป ไลบรารี `expo-location` จึงจัดเตรียมความสามารถด้านภูมิสารสนเทศย้อนกลับ (Reverse Geocoding) ผ่านฟังก์ชัน `reverseGeocodeAsync()` เพื่อแปลงค่าระบุตำแหน่งเชิงตัวเลขให้กลายเป็นอาร์เรย์ของออบเจกต์ข้อมูลที่อยู่จริง เช่น ชื่ออาคาร ถนน เขตหรืออำเภอ จังหวัด และรหัสไปรษณีย์

### ตัวอย่างคำสั่งแปลงพิกัด

```tsx
const getAddressFromCoords = async (latitude: number, longitude: number) => {
  try {
    // ส่งละติจูดและลองจิจูดไปถอดข้อมูลภูมิภาค
    const addressResponse = await Location.reverseGeocodeAsync({
      latitude: latitude,
      longitude: longitude,
    });

    if (addressResponse.length > 0) {
      const address = addressResponse[0];
      // ตัวอย่างการดึงฟิลด์ข้อมูลที่อยู่
      console.log(`ที่อยู่: ถนน ${address.street}, อำเภอ ${address.district}, จังหวัด ${address.region}`);
    }
  } catch (error) {
    console.error('การแปลงที่อยู่ล้มเหลว:', error);
  }
};
```

---

## 9.4 การติดตั้งและจัดแสดงแผนที่ด้วย react-native-maps

สำหรับการเรนเดอร์แผนที่เชิงโต้ตอบ (Interactive Maps) ที่เปิดโอกาสให้ผู้ใช้งานสามารถใช้นิ้วเลื่อนสำรวจพื้นที่ ย่อหรือขยายระดับการมองเห็น และสังเกตตำแหน่งสถานที่สำคัญได้อย่างลื่นไหล นักพัฒนาสามารถติดตั้งไลบรารีมาตรฐาน `react-native-maps` (React Native Maps, 2024) เข้าสู่โครงการผ่านคำสั่งต่อไปนี้

```bash
npx expo install react-native-maps
```

โครงสร้างการทำงานของไลบรารีประกอบด้วยสองคอมโพเนนต์สำคัญที่ทำงานร่วมกัน ได้แก่ คอมโพเนนต์ `<MapView>` ซึ่งทำหน้าที่เป็นคอนเทนเนอร์หลักสำหรับวาดผืนแผนที่ภูมิศาสตร์ลงบนพื้นที่หน้าจอของอุปกรณ์ และคอมโพเนนต์ `<Marker>` ซึ่งเป็นองค์ประกอบลูกที่วางซ้อนอยู่ภายใน `<MapView>` สำหรับแสดงสัญลักษณ์หมุดปักตำแหน่ง (Map Pin) ณ พิกัดละติจูดและลองจิจูดที่ต้องการเน้นความสำคัญ

---

## 9.5 การควบคุมแผนที่ (Region) และการใช้งาน Marker

การกำหนดจุดศูนย์กลางของมุมกล้องและระดับความลึกในการซูมบนคอมโพเนนต์ `<MapView>` จะควบคุมผ่านพร็อพส์ `region` หรือ `initialRegion` ซึ่งรับค่าเป็นออบเจกต์ที่ประกอบด้วยคุณสมบัติหลัก 4 ประการดังต่อไปนี้

1) คุณสมบัติ `latitude` ใช้ระบุค่าละติจูดของจุดพิกัดที่ต้องการตั้งเป็นกึ่งกลางหน้าจอแผนที่
2) คุณสมบัติ `longitude` ใช้ระบุค่าลองจิจูดของจุดพิกัดที่ต้องการตั้งเป็นกึ่งกลางหน้าจอแผนที่
3) คุณสมบัติ `latitudeDelta` ใช้กำหนดขอบเขตมุมมองในแนวตั้ง โดยค่าตัวเลขยิ่งน้อยจะยิ่งซูมขยายเข้าใกล้ระดับถนนและซอยมากขึ้น
4) คุณสมบัติ `longitudeDelta` ใช้กำหนดขอบเขตมุมมองในแนวนอนควบคู่กับแนวตั้งเพื่อควบคุมสัดส่วนการซูมของแผนที่

```tsx
import React from 'react';
import { StyleSheet, View } from 'react-native';
import MapView, { Marker } from 'react-native-maps';

export default function SimpleMap() {
  return (
    <View style={styles.container}>
      <MapView
        style={styles.map}
        // กำหนดตำแหน่งศูนย์กลางกล้องแผนที่เริ่มต้น (กรุงเทพมหานคร)
        initialRegion={{
          latitude: 13.7563,
          longitude: 100.5018,
          latitudeDelta: 0.05,
          longitudeDelta: 0.05,
        }}
      >
        {/* ปักหมุดตำแหน่ง ณ เสาชิงช้า */}
        <Marker
          coordinate={{ latitude: 13.7519, longitude: 100.5012 }}
          title="เสาชิงช้า"
          description="จุดเช็คอินใจกลางกรุงเทพมหานคร"
        />
      </MapView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  map: { width: '100%', height: '100%' },
});
```

---

## 9.6 การใช้งานเซนเซอร์ตรวจความเร่งด้วย expo-sensors (Accelerometer)

สมาร์ทโฟนยุคใหม่ติดตั้งชิปเซนเซอร์ตรวจจับการเคลื่อนไหวภายในตัวเครื่องสำหรับวัดมุมเอียง การหมุน และแรงเร่งเชิงกล โดยไลบรารี `expo-sensors` (Expo, 2024) ช่วยให้นักพัฒนาสามารถเข้าถึงสตรีมข้อมูลทางกายภาพของอุปกรณ์ได้อย่างสะดวก

### การดาวน์โหลดแพ็กเกจ

การติดตั้งไลบรารีเซนเซอร์สำหรับโครงการ Expo สามารถดำเนินการด้วยคำสั่งต่อไปนี้

```bash
npx expo install expo-sensors
```

### การใช้งาน Accelerometer (เซนเซอร์วัดแรงเร่ง)

โมดูล `Accelerometer` ทำหน้าที่รายงานค่าความเร่งตามระบบพิกัดสามมิติที่อ้างอิงกับแรงโน้มถ่วงและการขยับตัวเครื่องจริง โดยค่าบนแกน `x` สะท้อนการเอียงหรือขยับเครื่องไปทางซ้ายและขวา ค่าบนแกน `y` สะท้อนการเอียงหรือขยับเครื่องไปด้านหน้าและด้านหลัง ส่วนค่าบนแกน `z` สะท้อนแรงดึงในแนวตั้งฉากกับระนาบหน้าจอของอุปกรณ์ ดังแสดงวิธีการลงทะเบียนรับข้อมูลในตัวอย่างต่อไปนี้

```tsx
import React, { useState, useEffect } from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { Accelerometer } from 'expo-sensors';

export default function MotionSensorApp() {
  const [data, setData] = useState({ x: 0, y: 0, z: 0 });
  const [subscription, setSubscription] = useState<any>(null);

  // 1. สั่งเปิดรับฟังการเปลี่ยนแปลงข้อมูลจากชิปเซนเซอร์
  const subscribe = () => {
    setSubscription(
      Accelerometer.addListener((accelerometerData) => {
        setData(accelerometerData);
      })
    );
    // ตั้งรอบเวลาตรวจรับข้อมูลทุก ๆ 200 มิลลิวินาที
    Accelerometer.setUpdateInterval(200);
  };

  // 2. ยกเลิกการดักฟลักซ์ข้อมูลเพื่อเซฟแบตเตอรี่เครื่อง
  const unsubscribe = () => {
    subscription && subscription.remove();
    setSubscription(null);
  };

  useEffect(() => {
    subscribe();
    // คืนค่าฟังก์ชัน Unsubscribe สำหรับ Cleanup ตอนปิดหน้าจอป้องกัน RAM รั่ว
    return () => unsubscribe();
  }, []);

  return (
    <View style={styles.container}>
      <Text style={styles.title}>ค่าความเร่ง Accelerometer</Text>
      <Text style={styles.coord}>X: {data.x.toFixed(3)}</Text>
      <Text style={styles.coord}>Y: {data.y.toFixed(3)}</Text>
      <Text style={styles.coord}>Z: {data.z.toFixed(3)}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, justifyContent: 'center', alignItems: 'center', backgroundColor: '#0f172a' },
  title: { fontSize: 18, color: '#38bdf8', fontWeight: 'bold', marginBottom: 12 },
  coord: { fontSize: 24, color: '#ffffff', fontFamily: 'monospace', marginVertical: 4 },
});
```

---

## 9.7 แนวทางการเขียนดักจับเหตุการณ์ปฏิเสธสิทธิ์และคืนค่าทรัพยากร (Permission Denied & Memory Cleanups)

การพัฒนาแอปพลิเคชันที่เชื่อมต่อกับฮาร์ดแวร์จำเป็นต้องยึดหลักปฏิบัติสำคัญสองประการเพื่อป้องกันปัญหาหน้าจอค้างและการใช้หน่วยความจำเกินขีดจำกัดของระบบปฏิบัติการ

### 1) การจัดการกรณีสิทธิ์การเข้าถึงถูกปฏิเสธ (Permission Rejection Fallback)

ในกรณีที่ผู้ใช้งานไม่อนุมัติสิทธิ์การเข้าถึงพิกัด GPS นักพัฒนาไม่ควรปล่อยให้แอปพลิเคชันแสดงพื้นที่ว่างเปล่าหรือหยุดทำงาน แต่ควรสลับส่วนติดต่อผู้ใช้มาแสดงข้อความอธิบายเหตุผลความจำเป็นในการใช้ตำแหน่ง พร้อมจัดเตรียมปุ่มคำสั่ง `Linking.openSettings()` เพื่อนำทางผู้ใช้เข้าสู่หน้าการตั้งค่าสิทธิ์ของระบบปฏิบัติการโดยตรงดังตัวอย่างต่อไปนี้

```tsx
import * as Linking from 'expo-linking';
import { Button, View, Text } from 'react-native';

const handleOpenSettings = () => {
  // สั่งสั่งระบบทางตรงไปที่แอปพลิเคชันตั้งค่าสิทธิ์บนโทรศัพท์
  Linking.openSettings();
};
```

### 2) การล้างและปิดสตรีมเซนเซอร์ (Memory Cleanups)

เซนเซอร์ฮาร์ดแวร์ เช่น Accelerometer และ Gyroscope จะส่งกระแสข้อมูลอัปเดตเข้าสู่แอปพลิเคชันอย่างต่อเนื่องตลอดเวลา หากเปิดรับข้อมูลทิ้งไว้โดยไม่ยกเลิกเมื่อผู้ใช้เปลี่ยนไปยังหน้าจออื่น กระบวนการรับข้อมูลจะยังคงทำงานค้างอยู่เบื้องหลัง ก่อให้เกิดปัญหาหน่วยความจำรั่วไหล (Memory Leak) และสิ้นเปลืองพลังงานแบตเตอรี่อย่างรุนแรง นักพัฒนาจึงต้องสั่งยกเลิกการรับฟังข้อมูลผ่านเมธอด `.remove()` ภายในฟังก์ชันคืนค่า (Cleanup Function) ของ `useEffect` ทุกครั้ง

## 9.8 สรุปท้ายบทเรียน

มาตรการคุ้มครองความเป็นส่วนตัวบนระบบปฏิบัติการเคลื่อนที่กำหนดให้แอปพลิเคชันต้องขออนุมัติสิทธิ์เข้าถึงพิกัดผ่านกลไก Runtime Permissions ทั้งในระดับเบื้องหน้า (Foreground) และเบื้องหลัง (Background) โดยระบบของ Expo SDK 54 จะส่งคืนสถานะการพิจารณาเป็นค่า `granted`, `denied` หรือ `undetermined` เมื่อใช้งานร่วมกับไลบรารี `expo-location` (Expo, 2024) นักพัฒนาต้องกำหนดข้อความขอสิทธิ์ในไฟล์ `app.json` แล้วจึงเรียกใช้ฟังก์ชัน `requestForegroundPermissionsAsync()` ควบคู่กับ `getCurrentPositionAsync()` เพื่ออ่านค่าละติจูดและลองจิจูดปัจจุบัน ตลอดจนสามารถใช้ฟังก์ชัน `reverseGeocodeAsync()` แปลงตัวเลขพิกัดให้เป็นข้อมูลที่อยู่ถนน อำเภอ และจังหวัดที่เข้าใจง่ายสำหรับผู้ใช้งาน

ในส่วนของการแสดงผลเชิงภูมิศาสตร์ ไลบรารี `react-native-maps` (React Native Maps, 2024) มอบคอมโพเนนต์ `MapView` สำหรับวาดแผนที่โต้ตอบโดยควบคุมจุดกึ่งกลางและระยะการซูมผ่านค่า `latitude`, `longitude`, `latitudeDelta` และ `longitudeDelta` ในพร็อพส์ `region` ร่วมกับการปักหมุดจุดสำคัญด้วยคอมโพเนนต์ `Marker` ขณะเดียวกัน การตรวจจับการเคลื่อนไหวทางกายภาพของตัวเครื่องสามารถดำเนินการผ่าน `Accelerometer` จากไลบรารี `expo-sensors` ที่รายงานค่าความเร่งสามแกนแบบเรียลไทม์ตามความถี่ที่ตั้งไว้ใน `setUpdateInterval` ทั้งนี้ แอปพลิเคชันที่มีคุณภาพต้องเตรียมทางออกกรณีถูกปฏิเสธสิทธิ์ด้วย `Linking.openSettings()` และต้องยกเลิกสตรีมเซนเซอร์ภายใน Cleanup Function ของ `useEffect` เสมอเพื่อป้องกันปัญหาหน่วยความจำรั่วไหลและประหยัดพลังงานแบตเตอรี่

---

## 9.9 แหล่งข้อมูลอ้างอิงและศึกษาเพิ่มเติม (References)

* Expo. (2024). *Location*. จาก https://docs.expo.dev/versions/v54.0.0/sdk/location/
* Expo. (2024). *Sensors*. จาก https://docs.expo.dev/versions/v54.0.0/sdk/sensors/
* React Native Maps. (2024). *React Native Maps Installation*. จาก https://github.com/react-native-maps/react-native-maps

---

← [ย้อนกลับแผนการสอน 01-lesson-plan.md](./01-lesson-plan.md) | [กลับหน้าสารบัญหลัก (Course Index)](../README.md) | [ทำแบบทดสอบถัดไป 03-quiz.md](./03-quiz.md) →
