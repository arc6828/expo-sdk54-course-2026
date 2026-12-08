# ปฏิบัติการบทที่ 9 การพัฒนาแอปพลิเคชันปักหมุดแผนที่และสั่นสะเทือนจดจำตำแหน่ง (Lab)

ปฏิบัติการนี้มุ่งฝึกทักษะการบูรณาการโมดูลฮาร์ดแวร์ของสมาร์ทโฟนเข้าด้วยกันอย่างเป็นระบบ โดยผู้เรียนจะได้ออกแบบและพัฒนาแอปพลิเคชันแผนที่นำทางและสั่นสะเทือนจดจำพิกัด (Interactive Location Map Tracker) ซึ่งดำเนินการขอสิทธิ์เข้าถึงตำแหน่ง อ่านค่าพิกัดดาวเทียมปัจจุบันของตัวเครื่อง แปลงพิกัดย้อนกลับเป็นชื่อถนนและจังหวัดจริง แสดงผลบนแผนที่โต้ตอบระยะใกล้พร้อมปักหมุดตำแหน่ง และเชื่อมโยงกับเซนเซอร์วัดความเร่ง (`Accelerometer`) เพื่อตรวจจับการเขย่าเครื่องสำหรับเลื่อนมุมกล้องแผนที่กลับมาโฟกัสจุดพิกัดปัจจุบันของผู้ใช้โดยอัตโนมัติ

---

## 1) วัตถุประสงค์การเรียนรู้
1.1) สามารถเขียนโค้ดควบคุมการขอสิทธิ์เข้าถึงพิกัดตำแหน่งขณะทำงาน (Runtime Location Permission) พร้อมจัดการหน้าจอสำรองเมื่อผู้ใช้ปฏิเสธสิทธิ์
1.2) สามารถประยุกต์ใช้ Reverse Geocoding แปลงละติจูดและลองจิจูดให้เป็นชื่อถนน อำเภอ และจังหวัดจริงเพื่อแสดงผลบนส่วนติดต่อผู้ใช้
1.3) สามารถกำหนดคอนเทนเนอร์แผนที่ `<MapView>` ร่วมกับหมุด `<Marker>` โดยตั้งค่าระยะการซูม Delta ได้อย่างคมชัดเหมาะสม
1.4) สามารถเชื่อมโยงสัญญาณจากเซนเซอร์วัดความเร่ง `Accelerometer` เพื่อสั่งเลื่อนมุมกล้องแผนที่เมื่อตรวจพบการเขย่าเครื่องได้สำเร็จ
1.5) สามารถเขียนโค้ดยกเลิกสตรีมเซนเซอร์ (Cleanup Listeners) ภายใน `useEffect` ได้อย่างถูกต้องเพื่อป้องกันหน่วยความจำรั่วไหล

---

## 2) โจทย์และข้อกำหนดปฏิบัติการ (Requirements)

ผู้เรียนต้องพัฒนาแอปพลิเคชันแสดงแผนที่และติดตามพิกัดตำแหน่งส่วนบุคคลให้ครบถ้วนตามข้อกำหนดต่อไปนี้

2.1) การจัดการสิทธิ์และการอ่านพิกัด ทันทีที่เปิดแอปพลิเคชันต้องส่งคำขอสิทธิ์ Foreground Location หากผู้ใช้ปฏิเสธสิทธิ์ให้แสดงการ์ดแจ้งเตือนพร้อมปุ่มกดที่เรียกใช้ `Linking.openSettings()` เพื่อนำทางไปยังหน้าตั้งค่าระบบทันที แต่หากได้รับอนุมัติสิทธิ์ให้อ่านค่าละติจูดและลองจิจูดปัจจุบัน นำไปแปลงเป็นที่อยู่จริงด้วย `reverseGeocodeAsync()` และแสดงชื่อถนน อำเภอ และจังหวัดไว้บนแถบข้อมูลด้านบนของหน้าจอ

2.2) การแสดงผลแผนที่และการปักหมุด กำหนดให้แสดงแผนที่ `<MapView>` บริเวณพื้นที่หลักด้านล่างโดยตั้งจุดกึ่งกลางเริ่มต้นที่พิกัดปัจจุบันของผู้ใช้ กำหนดค่าระยะซูม `latitudeDelta` เท่ากับ `0.01` และ `longitudeDelta` เท่ากับ `0.01` เพื่อให้มองเห็นรายละเอียดระดับถนนอย่างชัดเจน พร้อมวางคอมโพเนนต์ `<Marker>` ปักหมุดณจุดพิกัดปัจจุบันโดยแสดงข้อความกำกับเมื่อแตะที่หมุด

2.3) การผสานเซนเซอร์ตรวจจับการเขย่าเครื่อง กำหนดให้ลงทะเบียนรับข้อมูลความเร่งแกน `x`, `y` และ `z` จากโมดูล `Accelerometer` หากตรวจพบว่าผู้ใช้เขย่าเครื่องหรือเอียงเครื่องด้วยแรงเร่งที่ค่าสัมบูรณ์บนแกน `x` หรือแกน `y` มีค่าเกินกว่า `1.8` ให้สั่งเลื่อนมุมกล้องของแผนที่ผ่านเมธอด `animateToRegion` กลับมาโฟกัสที่พิกัดปัจจุบันของผู้ใช้โดยอัตโนมัติอย่างนุ่มนวล

2.4) ความปลอดภัยในการคืนค่าทรัพยากร กำหนดให้ผู้เรียนต้องเขียนฟังก์ชันยกเลิกการรับข้อมูลเซนเซอร์ผ่านคำสั่ง `.remove()` ส่งคืนในส่วน Cleanup Function ของ `useEffect` เพื่อล้างตัวดักฟังออกจากหน่วยความจำทันทีเมื่อคอมโพเนนต์ถูกถอดออกจากหน้าจอ

---

## 3) ขั้นตอนการลงมือปฏิบัติ (Step-by-Step Tutorial)

### ขั้นตอนที่ 1 ติดตั้งไลบรารีตำแหน่ง แผนที่ และเซนเซอร์

1) เปิดเทอร์มินัลในโฟลเดอร์โครงการและรันคำสั่งติดตั้งแพ็กเกจสำหรับเข้าถึงพิกัดดาวเทียม แผนที่โต้ตอบ และเซนเซอร์ตัวเครื่อง

```bash
npx expo install expo-location react-native-maps expo-sensors
```

### ขั้นตอนที่ 2 ตั้งค่าข้อความขอสิทธิ์ในไฟล์ `app.json`

1) เปิดไฟล์ `app.json` และเพิ่มการตั้งค่าปลั๊กอิน `expo-location` เพื่อระบุข้อความอธิบายเหตุผลการขอเข้าถึงตำแหน่งขณะใช้งานแอปพลิเคชัน

```json
{
  "expo": {
    "plugins": [
      [
        "expo-location",
        {
          "locationWhenInUsePermission": "เราจำเป็นต้องเข้าถึงพิกัด GPS เพื่อแสดงจุดสีน้ำเงินบนแผนที่ของคุณ"
        }
      ]
    ]
  }
}
```

### ขั้นตอนที่ 3 ออกแบบปุ่มลัดเปิดหน้าการตั้งค่าเมื่อถูกปฏิเสธสิทธิ์

1) นำเข้าโมดูล `expo-linking` และสร้างปุ่มกดสำหรับเรียกคำสั่ง `Linking.openSettings()` เพื่อให้ผู้ใช้สามารถสลับไปเปิดสิทธิ์ตำแหน่งในเมนูตั้งค่าของระบบปฏิบัติการได้สะดวก

```tsx
import * as Linking from 'expo-linking';

// ปุ่มกดนำทางข้ามระบบ Sandbox
<TouchableOpacity 
  style={styles.settingsButton} 
  onPress={() => Linking.openSettings()}
>
  <Text style={styles.buttonText}>เปิดตั้งค่าสิทธิ์บนระบบเครื่อง</Text>
</TouchableOpacity>
```

### ขั้นตอนที่ 4 เชื่อมโยง Accelerometer เข้ากับ MapView ผ่านตัวแปรอ้างอิง Ref

1) สร้างตัวแปรอ้างอิง `mapRef` ด้วย `useRef` ผูกเข้ากับคอมโพเนนต์ `<MapView>`
2) ตรวจสอบค่าความเร่งจากเซนเซอร์เมื่อเกินเกณฑ์ที่กำหนดเพื่อสั่งเลื่อนกล้องแผนที่กลับมายังพิกัดปัจจุบันด้วยเมธอด `animateToRegion` ในระยะเวลา 1,000 มิลลิวินาที

```tsx
const mapRef = React.useRef<MapView | null>(null);

// หากแรงเหวี่ยงเซนเซอร์เขย่าเกินพิกัด ให้เลื่อนศูนย์กลางกลับมา
if (Math.abs(x) > 1.8 || Math.abs(y) > 1.8) {
  mapRef.current?.animateToRegion({
    latitude: currentCoords.latitude,
    longitude: currentCoords.longitude,
    latitudeDelta: 0.01,
    longitudeDelta: 0.01,
  }, 1000); // ดีดกล้องสไลด์นุ่มนวลในเวลา 1 วินาที
}
```

---

## 4. โค้ดเฉลยฉบับสมบูรณ์ (Complete Solution)

ผู้เรียนสามารถคัดลอกรหัสต้นฉบับสมบูรณ์ด้านล่างนี้ บันทึกทับในไฟล์หลักของโครงการ (เช่น `app/index.tsx`) เพื่อรันสตรีมนำพิกัดดาวเทียมขึ้นระบบแผนที่พร้อมระบบสั่นตรวจจับการเขย่า

```tsx
import React, { useState, useEffect, useRef } from 'react';
import { 
  StyleSheet, 
  Text, 
  View, 
  ActivityIndicator, 
  TouchableOpacity, 
  Alert, 
  SafeAreaView 
} from 'react-native';
import * as Location from 'expo-location';
import MapView, { Marker } from 'react-native-maps';
import { Accelerometer } from 'expo-sensors';
import * as Linking from 'expo-linking';

// โมเดลเก็บข้อมูลพิกัด
interface Coords {
  latitude: number;
  longitude: number;
}

export default function InteractiveLocationTracker() {
  const [hasPermission, setHasPermission] = useState<boolean | null>(null);
  const [currentCoords, setCurrentCoords] = useState<Coords | null>(null);
  const [address, setAddress] = useState<string>('กำลังค้นหาที่อยู่ของคุณ...');
  const [isLoading, setIsLoading] = useState<boolean>(true);
  
  // ตัวแปรเก็บค่าพิกัดความเร่งเซนเซอร์
  const [accelerometerData, setAccelerometerData] = useState({ x: 0, y: 0, z: 0 });
  const accelerometerSubscription = useRef<any>(null);
  
  // ตัวอ้างอิงออบเจกต์ MapView เพื่อส่งคำสั่งจัดเฟรมกล้อง
  const mapRef = useRef<MapView | null>(null);

  useEffect(() => {
    setupLocationAndSensors();

    // คืนค่าฟังก์ชัน Cleanup เมื่อถอนหน้าจอป้องกัน RAM รั่ว
    return () => {
      stopAccelerometerListening();
    };
  }, []);

  // 1. ฟังก์ชันจัดระเบียบสิทธิ์และการดึงพิกัดเริ่มต้น
  const setupLocationAndSensors = async () => {
    try {
      setIsLoading(true);
      
      // ขออนุมัติเข้าถึง Location
      const { status } = await Location.requestForegroundPermissionsAsync();
      if (status !== 'granted') {
        setHasPermission(false);
        setIsLoading(false);
        return;
      }
      
      setHasPermission(true);
      
      // อ่านค่าพิกัดปัจจุบัน
      const location = await Location.getCurrentPositionAsync({
        accuracy: Location.Accuracy.Balanced,
      });
      
      const coordsObj = {
        latitude: location.coords.latitude,
        longitude: location.coords.longitude
      };
      
      setCurrentCoords(coordsObj);
      
      // ดึงที่อยู่ถนนจริงจากพิกัด GPS (Reverse Geocode)
      const reverseResponse = await Location.reverseGeocodeAsync(coordsObj);
      if (reverseResponse.length > 0) {
        const addr = reverseResponse[0];
        const streetName = addr.street || addr.name || 'ไม่มีระบุถนน';
        const districtName = addr.district || 'ไม่มีระบุอำเภอ';
        const regionName = addr.region || 'ไม่มีระบุจังหวัด';
        setAddress(`📍 ${streetName}, อ.${districtName}, จ.${regionName}`);
      }

      // เริ่มต้นดักฟังข้อมูลเซนเซอร์เขย่า
      startAccelerometerListening(coordsObj);
      
    } catch (error) {
      console.error(error);
      Alert.alert('ข้อผิดพลาด', 'ไม่สามารถเชื่อมต่อระบบ GPS หรือระบุพิกัดในเครื่องได้');
    } finally {
      setIsLoading(false);
    }
  };

  // 2. ฟังก์ชันจดจำสัญญาณ Accelerometer
  const startAccelerometerListening = (coords: Coords) => {
    // กำหนดรอบการดึงข้อมูลเซนเซอร์ถี่ขึ้น (200 มิลลิวินาที)
    Accelerometer.setUpdateInterval(200);
    
    accelerometerSubscription.current = Accelerometer.addListener((data) => {
      setAccelerometerData(data);
      
      // ตรวจสอบเงื่อนไขการเขย่าเครื่อง (เช็คความแรงขยับแกน x หรือ y เกิน 1.8)
      if (Math.abs(data.x) > 1.8 || Math.abs(data.y) > 1.8) {
        // บังคับเลื่อนแผนที่วิ่งกลับมาที่จุดพิกัดปัจจุบันของผู้ใช้
        mapRef.current?.animateToRegion({
          latitude: coords.latitude,
          longitude: coords.longitude,
          latitudeDelta: 0.01,
          longitudeDelta: 0.01,
        }, 1000); // สไลด์กล้องแผนที่ใน 1 วินาที
      }
    });
  };

  const stopAccelerometerListening = () => {
    if (accelerometerSubscription.current) {
      accelerometerSubscription.current.remove();
      accelerometerSubscription.current = null;
    }
  };

  // 3. ฟังก์ชันปุ่มกดสปอตไลท์ด่วน (Manual Refocus)
  const handleManualCenter = () => {
    if (currentCoords) {
      mapRef.current?.animateToRegion({
        latitude: currentCoords.latitude,
        longitude: currentCoords.longitude,
        latitudeDelta: 0.01,
        longitudeDelta: 0.01,
      }, 800);
    }
  };

  // 4. แสดงกรณีสิทธิ์เข้าใช้งานถูกระงับ
  if (hasPermission === false) {
    return (
      <SafeAreaView style={styles.errorContainer}>
        <View style={styles.errorCard}>
          <Text style={styles.errorEmoji}>🚫</Text>
          <Text style={styles.errorTitle}>ระบบสิทธิ์ตำแหน่งถูกปิดกั้น</Text>
          <Text style={styles.errorDesc}>
            แอปพลิเคชันจำเป็นต้องเข้าใช้งานพิกัด GPS เพื่อทำจัดเรนเดอร์ภาพแผนที่แสดงจุดพิกัดส่วนบุคคล กรุณาเปิดอนุมัติสิทธิ์ในแอปการตั้งค่า
          </Text>
          <TouchableOpacity 
            style={styles.settingsButton}
            onPress={() => Linking.openSettings()}
          >
            <Text style={styles.settingsButtonText}>เปิดหน้าต่างตั้งค่าสิทธิ์แอป</Text>
          </TouchableOpacity>
          <TouchableOpacity 
            style={styles.retryButton}
            onPress={setupLocationAndSensors}
          >
            <Text style={styles.retryButtonText}>🔄 ลองขอสิทธิ์ใหม่อีกครั้ง</Text>
          </TouchableOpacity>
        </View>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.safeArea}>
      <View style={styles.container}>
        
        {/* แผงควบคุมแสดงรายละเอียดที่อยู่ด้านบนสุด */}
        <View style={styles.addressPanel}>
          <Text style={styles.addressTitle}>พิกัดปัจจุบันของคุณ</Text>
          <Text style={styles.addressText} numberOfLines={2}>
            {isLoading ? '⏳ กำลังค้นหาข้อมูลตำแหน่งพิกัดดาวเทียม...' : address}
          </Text>
          {currentCoords && (
            <Text style={styles.coordsSub}>
              Lat: {currentCoords.latitude.toFixed(5)}, Lng: {currentCoords.longitude.toFixed(5)}
            </Text>
          )}
        </View>

        {/* ส่วนแสดงแผนที่ระบุพิกัดภูมิศาสตร์ */}
        <View style={styles.mapContainer}>
          {isLoading || !currentCoords ? (
            <View style={styles.loadingWrapper}>
              <ActivityIndicator size="large" color="#38bdf8" />
              <Text style={styles.loadingText}>กำลังจับคู่แผนที่กับสัญญาณดาวเทียม...</Text>
            </View>
          ) : (
            <>
              <MapView
                ref={mapRef}
                style={styles.map}
                initialRegion={{
                  latitude: currentCoords.latitude,
                  longitude: currentCoords.longitude,
                  latitudeDelta: 0.01,
                  longitudeDelta: 0.01,
                }}
                showsUserLocation={true}
              >
                {/* ปักเข็มหมุดแสดงพิกัดผู้ใช้ */}
                <Marker
                  coordinate={{
                    latitude: currentCoords.latitude,
                    longitude: currentCoords.longitude
                  }}
                  title="ตำแหน่งของคุณ"
                  description="ปักหมุดตรงพิกัดตาม GPS"
                />
              </MapView>

              {/* ปุ่มควบคุมแบบลอยตัว (Floating action buttons over map) */}
              <TouchableOpacity 
                style={styles.floatingButton} 
                onPress={handleManualCenter}
              >
                <Text style={styles.floatingButtonText}>🎯 ซิงก์กล้องที่จุดคุณ</Text>
              </TouchableOpacity>

              {/* แถบรายงานค่าเซนเซอร์ความเร่งด้านขวาล่าง */}
              <View style={styles.sensorInfoBox}>
                <Text style={styles.sensorText}>เขย่าเครื่องเบาๆ เพื่อจัดศูนย์กลาง</Text>
                <Text style={styles.sensorTextVal}>
                  X: {accelerometerData.x.toFixed(2)}, Y: {accelerometerData.y.toFixed(2)}
                </Text>
              </View>
            </>
          )}
        </View>
      </View>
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
  },
  addressPanel: {
    backgroundColor: '#1e293b',
    padding: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#334155',
  },
  addressTitle: {
    color: '#38bdf8',
    fontWeight: 'bold',
    fontSize: 12,
    textTransform: 'uppercase',
    letterSpacing: 1,
  },
  addressText: {
    color: '#ffffff',
    fontSize: 15,
    fontWeight: 'bold',
    marginTop: 4,
  },
  coordsSub: {
    color: '#94a3b8',
    fontFamily: 'monospace',
    fontSize: 11,
    marginTop: 4,
  },
  mapContainer: {
    flex: 1,
    position: 'relative',
  },
  map: {
    width: '100%',
    height: '100%',
  },
  loadingWrapper: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#0f172a',
  },
  loadingText: {
    color: '#94a3b8',
    marginTop: 12,
    fontSize: 14,
  },
  floatingButton: {
    position: 'absolute',
    bottom: 20,
    left: 20,
    backgroundColor: '#38bdf8',
    paddingVertical: 12,
    paddingHorizontal: 20,
    borderRadius: 24,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 5,
    elevation: 6,
  },
  floatingButtonText: {
    color: '#0f172a',
    fontWeight: 'bold',
    fontSize: 14,
  },
  sensorInfoBox: {
    position: 'absolute',
    bottom: 20,
    right: 20,
    backgroundColor: 'rgba(15, 23, 42, 0.85)',
    padding: 10,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: '#334155',
    alignItems: 'flex-end',
  },
  sensorText: {
    color: '#94a3b8',
    fontSize: 10,
  },
  sensorTextVal: {
    color: '#38bdf8',
    fontFamily: 'monospace',
    fontSize: 11,
    fontWeight: 'bold',
    marginTop: 2,
  },
  errorContainer: {
    flex: 1,
    backgroundColor: '#0f172a',
    justifyContent: 'center',
    padding: 24,
  },
  errorCard: {
    backgroundColor: '#1e293b',
    borderRadius: 24,
    padding: 24,
    alignItems: 'center',
    borderWidth: 1,
    borderColor: '#334155',
  },
  errorEmoji: {
    fontSize: 48,
    marginBottom: 16,
  },
  errorTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#ffffff',
    marginBottom: 10,
  },
  errorDesc: {
    fontSize: 14,
    color: '#cbd5e1',
    textAlign: 'center',
    lineHeight: 22,
    marginBottom: 24,
  },
  settingsButton: {
    backgroundColor: '#ef4444',
    paddingVertical: 12,
    paddingHorizontal: 24,
    borderRadius: 12,
    width: '100%',
    alignItems: 'center',
    marginBottom: 12,
  },
  settingsButtonText: {
    color: '#ffffff',
    fontWeight: 'bold',
    fontSize: 14,
  },
  retryButton: {
    backgroundColor: 'transparent',
    paddingVertical: 12,
    width: '100%',
    alignItems: 'center',
    borderWidth: 1,
    borderColor: '#334155',
    borderRadius: 12,
  },
  retryButtonText: {
    color: '#94a3b8',
    fontWeight: 'bold',
    fontSize: 14,
  },
});
```

---

← [ย้อนกลับแบบทดสอบ 03-quiz.md](./03-quiz.md) | [กลับหน้าสารบัญหลัก (Course Index)](../README.md) | [ศึกษาบทเรียนถัดไป บทที่ 10](../chapter-10-camera-imagepicker/) →
