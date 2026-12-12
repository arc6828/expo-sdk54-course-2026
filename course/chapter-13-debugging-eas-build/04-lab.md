# ปฏิบัติการบทที่ 13 การดีบั๊กแอปพลิเคชันและการจัดทำไฟล์ติดตั้ง APK ผ่านระบบ EAS Build (Lab)

ปฏิบัติการในบทเรียนสุดท้ายนี้มุ่งเน้นกระบวนการจัดเตรียมความพร้อมของแอปพลิเคชันสู่ระดับการใช้งานจริง โดยผู้เรียนจะได้ปรับแต่งไฟล์คุณลักษณะระบบของแอปพลิเคชัน (`app.json`) กำหนดโปรไฟล์การคอมไพล์บนคลาวด์เพื่อรับไฟล์ติดตั้ง Android Package (`eas.json`) ฝึกใช้คำสั่งตรวจสอบความเข้ากันได้ของไลบรารีสำหรับการอัปเกรด SDK ออกแบบหน้าจอแดชบอร์ดวินิจฉัยข้อผิดพลาดด้วยเครื่องมือดีบั๊กเกอร์ และรันชุดคำสั่งส่งซอร์สโค้ดขึ้นบิลด์บนระบบคลาวด์ของบริการ EAS Build

---

## 1) วัตถุประสงค์การเรียนรู้
1.1) สามารถแก้ไขไฟล์ `app.json` เพื่อลงทะเบียนชื่อแพ็คเกจที่เป็นเอกลักษณ์ (Android Package Name) และหมายเลขเวอร์ชันตามหลักเกณฑ์สากลได้ถูกต้อง
1.2) สามารถจัดสรรและกำหนดค่าโปรไฟล์สำหรับประกอบไฟล์ APK ลงในไฟล์ `eas.json` ได้ถูกต้อง
1.3) สามารถเรียกใช้ชุดคำสั่ง `npx expo install --fix` และล้างหน่วยความจำแคชของ Metro เพื่อรับมือกับการอัปเกรดรุ่น Expo SDK ได้สำเร็จ
1.4) สามารถใช้งาน Chrome Developer Tools ในการระบุจุดเกิดเหตุของข้อผิดพลาดประเภท JavaScript Crash ในคอมโพเนนต์ได้สำเร็จ
1.5) สามารถใช้งาน EAS CLI ในการส่งซอร์สโค้ดขึ้นบิลด์บนคลาวด์จนได้รับลิงก์ดาวน์โหลดหรือรหัส QR Code สำหรับไฟล์ติดตั้งจริง

---

## 2) โจทย์และข้อกำหนดปฏิบัติการ

ผู้เรียนต้องจัดสร้างโครงการ React Native Expo โดยเตรียมไฟล์สำคัญ 3 ส่วน ได้แก่ ไฟล์ `app.json` สำหรับลงทะเบียนชื่อแอปพลิเคชัน ไอคอน และรหัสแพ็คเกจรูปแบบโดเมนย้อนกลับ ไฟล์ `eas.json` สำหรับกำหนดโปรไฟล์การบิลด์แบบ `preview` ให้สร้างไฟล์ติดตั้งนามสกุล `.apk` และไฟล์ `app/index.tsx` สำหรับสร้างหน้าจอแดชบอร์ดวินิจฉัยระบบพร้อมปุ่มจำลองข้อผิดพลาดเพื่อทดสอบผ่านเครื่องมือดีบั๊กเกอร์

### รายละเอียดการตั้งค่าหน้าจอจำลองข้อผิดพลาดและวินิจฉัยระบบ
2.1) ส่วนหน้าจอวินิจฉัย (Diagnostics UI) ทำหน้าที่แสดงรายงานสถานะคุณสมบัติของแอปพลิเคชัน ได้แก่ หมายเลขเวอร์ชันและชื่อระบบปฏิบัติการที่กำลังทำงาน
2.2) ปุ่มดีบั๊กจำลองข้อผิดพลาด (Trigger Simulation Crash) เมื่อผู้ใช้กดปุ่มจะเรียกฟังก์ชันที่จำลองเหตุการณ์ Runtime Crash เช่น การอ่านค่าคุณสมบัติจากตัวแปรที่เป็น `undefined` เพื่อฝึกใช้เครื่องมือ Chrome DevTools วิเคราะห์ตำแหน่งข้อผิดพลาดจาก Stack Trace
2.3) ปุ่มทดสอบความเสถียรปกติ (Run Normal API Mock) สำหรับกดทดสอบการทำงานในสภาวะปกติเพื่อเปรียบเทียบผลลัพธ์ในหน้าต่าง Console

---

## 3) ขั้นตอนการลงมือปฏิบัติ

### ขั้นตอนที่ 1 การติดตั้งเครื่องมือ EAS CLI และยืนยันตัวตน
สั่งรันคำสั่งติดตั้งเครื่องมือจัดการการบิลด์ลงในระบบส่วนกลางของเครื่องคอมพิวเตอร์ดังนี้
```bash
npm install -g eas-cli
```
จากนั้นดำเนินการลงชื่อเข้าสู่ระบบด้วยบัญชีผู้พัฒนาของแพลตฟอร์ม Expo ดังนี้
```bash
eas login
```

### ขั้นตอนที่ 2 แนวทางการกำหนดรหัสโดเมนย้อนกลับใน `app.json`
เปิดไฟล์ `app.json` และเพิ่มการตั้งค่าภายใต้คีย์ `"android"` โดยระบุรหัส `"package"` ในรูปแบบชื่อโดเมนย้อนกลับที่ไม่ซ้ำกับแอปอื่น เช่น `"com.student.diaryapp"` พร้อมกำหนดค่า `"versionCode"` เริ่มต้นเป็น `1` (และกำหนด `"bundleIdentifier"` ภายใต้คีย์ `"ios"` ในรูปแบบเดียวกัน)

### ขั้นตอนที่ 3 แนวทางการตั้งค่าโปรไฟล์บิลด์ไฟล์ APK ใน `eas.json`
รันคำสั่ง `eas build:configure` เพื่อให้ระบบสร้างไฟล์ `eas.json` จากนั้นเข้าไปปรับแก้ภายในออบเจกต์โปรไฟล์ `"preview"` โดยกำหนด `"distribution"` เป็น `"internal"` และเพิ่มออบเจกต์ย่อย `"android"` ที่ระบุค่า `"buildType"` เป็น `"apk"` เพื่อบังคับให้เซิร์ฟเวอร์คลาวด์ส่งออกไฟล์ติดตั้งนามสกุล `.apk` สำหรับนำไปติดตั้งบนสมาร์ทโฟน Android โดยตรง

### ขั้นตอนที่ 4 การตรวจสอบความเข้ากันได้ของไลบรารีและการล้างแคชระบบ
ก่อนส่งมอบซอร์สโค้ดขึ้นระบบคลาวด์หรือภายหลังการอัปเกรดรุ่นของ SDK หลัก ให้รันคำสั่งปรับรุ่นไลบรารีทั้งหมดใน `package.json` ให้สอดคล้องกันดังนี้
```bash
npx expo install --fix
```
จากนั้นสั่งล้างหน่วยความจำแคชของเซิร์ฟเวอร์ Metro Bundler ที่สะสมค้างอยู่ด้วยคำสั่งต่อไปนี้
```bash
npx expo start -c
```

### ขั้นตอนที่ 5 การเปิดเครื่องมือตรวจสอบข้อผิดพลาด Chrome DevTools
เริ่มต้นรันเซิร์ฟเวอร์นักพัฒนาตามปกติดังนี้
```bash
npx expo start
```
ขณะที่โปรแกรมกำลังทำงาน ให้กดปุ่มคีย์ลัด `j` บนคีย์บอร์ดในหน้าต่างเทอร์มินัลเพื่อเปิดหน้าต่าง Chrome DevTools เชื่อมต่อกับแอปพลิเคชันสำหรับตรวจสอบ Console และฝึกวางจุดหยุดการทำงาน Breakpoints

### ขั้นตอนที่ 6 การสั่งบิลด์แอปพลิเคชันบนระบบคลาวด์ EAS Build
เปิดหน้าต่างเทอร์มินัลและรันคำสั่งส่งซอร์สโค้ดขึ้นไปคอมไพล์บนเซิร์ฟเวอร์คลาวด์ของ Expo เพื่อรับลิงก์ดาวน์โหลดไฟล์ติดตั้ง APK ดังนี้
```bash
eas build --platform android --profile preview
```

---

## 4. โค้ดเฉลยฉบับสมบูรณ์ (Complete Solution)

ผู้เรียนสามารถกำหนดค่าไฟล์สำคัญทั้ง 3 ไฟล์ตามซอร์สโค้ดเฉลยฉบับสมบูรณ์ต่อไปนี้:

### ไฟล์ที่ 1: รหัสคอนฟิก `app.json`
```json
{
  "expo": {
    "name": "SecureDiary",
    "slug": "secure-diary",
    "version": "1.0.0",
    "orientation": "portrait",
    "icon": "./assets/icon.png",
    "userInterfaceStyle": "dark",
    "splash": {
      "image": "./assets/splash.png",
      "resizeMode": "contain",
      "backgroundColor": "#0f172a"
    },
    "ios": {
      "supportsTablet": true,
      "bundleIdentifier": "com.student.securediary"
    },
    "android": {
      "adaptiveIcon": {
        "foregroundImage": "./assets/adaptive-icon.png",
        "backgroundColor": "#0f172a"
      },
      "package": "com.student.securediary",
      "versionCode": 1
    },
    "web": {
      "favicon": "./assets/favicon.png"
    }
  }
}
```

### ไฟล์ที่ 2: รหัสคอนฟิก `eas.json`
```json
{
  "cli": {
    "version": ">= 10.0.0"
  },
  "build": {
    "development": {
      "developmentClient": true,
      "distribution": "internal"
    },
    "preview": {
      "distribution": "internal",
      "android": {
        "buildType": "apk"
      }
    },
    "production": {
      "distribution": "store"
    }
  },
  "submit": {
    "production": {}
  }
}
```

### ไฟล์ที่ 3: โค้ดอินเทอร์เฟซวินิจฉัย `app/index.tsx`
```tsx
import React, { useState } from 'react';
import { 
  StyleSheet, 
  Text, 
  View, 
  TouchableOpacity, 
  ScrollView, 
  SafeAreaView, 
  Platform, 
  Alert 
} from 'react-native';

interface BugLog {
  id: number;
  time: string;
  type: 'info' | 'error';
  message: string;
}

export default function DiagnosticsDashboard() {
  const [logs, setLogs] = useState<BugLog[]>([]);
  const [triggerCrash, setTriggerCrash] = useState(false);

  const addLog = (type: 'info' | 'error', message: string) => {
    const newLog: BugLog = {
      id: Date.now(),
      time: new Date().toLocaleTimeString(),
      type,
      message
    };
    setLogs((prev) => [newLog, ...prev]);
  };

  // 1. จำลองการยิงเรียกใช้งาน API ปกติ
  const handleNormalOperation = () => {
    addLog('info', 'เรียกใช้งาน API ดึงข้อมูลตามปกติสำเร็จ');
  };

  // 2. จงใจทริกเกอร์ให้เกิด JavaScript Error เพื่อใช้ทดสอบกับ Chrome DevTools
  const handleTriggerMockError = () => {
    try {
      addLog('info', 'กำลังเตรียมทริกเกอร์ JavaScript Error...');
      
      // การทำงานที่ผิดพลาด: พยายามเข้าถึงคุณสมบัติจากตัวแปรที่เป็น undefined
      const mockUserData: any = undefined;
      const userProfileName = mockUserData.profile.name; // จุดนี้จะระเบิดและเด้ง Error ทันที!
      
      console.log(userProfileName);
    } catch (error: any) {
      // ดักข้อความส่งเข้าดีบั๊กเกอร์แอป
      addLog('error', `ดักจับข้อผิดพลาดสำเร็จ: ${error.message}`);
      console.error('พบข้อบกพร่องในระบบ (ดูรายละเอียดใน Console):', error);
      Alert.alert('ตรวจสอบพบคอขวดข้อผิดพลาด', error.message);
    }
  };

  // 3. จำลองพฤติกรรมการแอปค้างพังเฉียบพลัน (สำหรับจำลอง Native Crash ในดีบั๊กเกอร์)
  const handleSimulateNativeCrash = () => {
    addLog('info', 'สั่งเปิดใช้งานจำลอง Runtime Crash ใน 1 วินาที...');
    setTimeout(() => {
      setTriggerCrash(true); // จะสั่งพ่นตัวแปรคอมโพเนนต์พัง
    }, 1000);
  };

  // เมื่อตัวแปรเป็น true ระบบจะพังการเรนเดอร์ทิ้งจำลอง
  if (triggerCrash) {
    const brokenData: any = null;
    return (
      <View style={styles.center}>
        <Text>{brokenData.nonExistentField.crashApp}</Text>
      </View>
    );
  }

  return (
    <SafeAreaView style={styles.safeArea}>
      <ScrollView contentContainerStyle={styles.container}>
        
        {/* หัวข้อเรื่อง */}
        <View style={styles.header}>
          <Text style={styles.headerTitle}>⚙️ App Diagnostics</Text>
          <Text style={styles.headerSubtitle}>โมดูลวินิจฉัยและจำลองข้อผิดพลาดเพื่อทดสอบดีบั๊กเกอร์</Text>
        </View>

        {/* ข้อมูล Metadata แอป */}
        <View style={styles.metadataCard}>
          <Text style={styles.cardTitle}>📌 ข้อมูลจำเพาะของแอป (App Metadata)</Text>
          <View style={styles.metaRow}>
            <Text style={styles.metaLabel}>ชื่อแอป (App Name):</Text>
            <Text style={styles.metaValue}>SecureDiary</Text>
          </View>
          <View style={styles.metaRow}>
            <Text style={styles.metaLabel}>รุ่นเวอร์ชัน (Version):</Text>
            <Text style={styles.metaValue}>1.0.0 (android/versionCode: 1)</Text>
          </View>
          <View style={styles.metaRow}>
            <Text style={styles.metaLabel}>รหัสแพ็คเกจ (Package):</Text>
            <Text style={styles.metaValue}>com.student.securediary</Text>
          </View>
          <View style={styles.metaRow}>
            <Text style={styles.metaLabel}>แพลตฟอร์มที่รัน (OS):</Text>
            <Text style={styles.metaValue}>{Platform.OS === 'ios' ? 'iOS' : 'Android'}</Text>
          </View>
        </View>

        {/* ปุ่มทริกเกอร์ระบบ */}
        <View style={styles.card}>
          <Text style={styles.cardTitle}>🛠️ แผงควบคุมดีบั๊กเกอร์ (Debug Controls)</Text>
          <Text style={styles.cardDesc}>
            ทดลองเชื่อมต่อ Chrome Developer Tools (คีย์ลัด 'j' ใน CLI) จากนั้นกดปุ่มจำลองด้านล่างเพื่อหัดตรวจวิเคราะห์สาเหตุของบั๊ก
          </Text>

          <TouchableOpacity style={styles.btnNormal} onPress={handleNormalOperation}>
            <Text style={styles.btnText}>🟢 ทริกเกอร์ทำงานปกติ (API Success)</Text>
          </TouchableOpacity>

          <TouchableOpacity style={styles.btnWarn} onPress={handleTriggerMockError}>
            <Text style={styles.btnText}>🟡 ทริกเกอร์ข้อผิดพลาด (Catchable Error)</Text>
          </TouchableOpacity>

          <TouchableOpacity style={styles.btnDanger} onPress={handleSimulateNativeCrash}>
            <Text style={styles.btnText}>🔴 ทริกเกอร์แอปพลิเคชันระเบิด (Fatal Render Crash)</Text>
          </TouchableOpacity>
        </View>

        {/* รายงาน Log Realtime บนจอภาพ */}
        <View style={styles.logCard}>
          <View style={styles.logHeaderRow}>
            <Text style={styles.cardTitle}>📜 บันทึกสถานะหน้าจอ (On-Screen Logs)</Text>
            <TouchableOpacity onPress={() => setLogs([])}>
              <Text style={styles.clearLogsText}>ล้างสเตต</Text>
            </TouchableOpacity>
          </View>

          <View style={styles.logScrollWrapper}>
            {logs.length === 0 ? (
              <Text style={styles.emptyLogsText}>ยังไม่มีความเคลื่อนไหวเกิดขึ้นในดีบั๊กเกอร์ขณะนี้</Text>
            ) : (
              logs.map((log) => (
                <View key={log.id} style={styles.logLine}>
                  <Text style={styles.logTime}>[{log.time}]</Text>
                  <Text style={log.type === 'error' ? styles.logErrorText : styles.logInfoText}>
                    {log.message}
                  </Text>
                </View>
              ))
            )}
          </View>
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
  center: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#7f1d1d',
  },
  container: {
    padding: 20,
  },
  header: {
    alignItems: 'center',
    marginVertical: 12,
  },
  headerTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#ffffff',
  },
  headerSubtitle: {
    fontSize: 12,
    color: '#64748b',
    textAlign: 'center',
    marginTop: 6,
    lineHeight: 18,
  },
  metadataCard: {
    backgroundColor: '#1e293b',
    borderRadius: 14,
    padding: 16,
    borderWidth: 1,
    borderColor: '#334155',
    marginBottom: 15,
  },
  cardTitle: {
    fontSize: 14,
    fontWeight: 'bold',
    color: '#ffffff',
    marginBottom: 10,
  },
  cardDesc: {
    color: '#94a3b8',
    fontSize: 11,
    lineHeight: 16,
    marginBottom: 12,
  },
  metaRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    paddingVertical: 6,
    borderBottomWidth: 1,
    borderBottomColor: '#0f172a',
  },
  metaLabel: {
    color: '#94a3b8',
    fontSize: 12,
  },
  metaValue: {
    color: '#38bdf8',
    fontSize: 12,
    fontWeight: '600',
    fontFamily: 'monospace',
  },
  card: {
    backgroundColor: '#1e293b',
    borderRadius: 14,
    padding: 16,
    borderWidth: 1,
    borderColor: '#334155',
    marginBottom: 15,
  },
  btnNormal: {
    backgroundColor: '#10b981',
    borderRadius: 8,
    height: 40,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 10,
  },
  btnWarn: {
    backgroundColor: '#f59e0b',
    borderRadius: 8,
    height: 40,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 10,
  },
  btnDanger: {
    backgroundColor: '#ef4444',
    borderRadius: 8,
    height: 40,
    justifyContent: 'center',
    alignItems: 'center',
  },
  btnText: {
    color: '#ffffff',
    fontWeight: 'bold',
    fontSize: 13,
  },
  logCard: {
    backgroundColor: '#0f172a',
    borderRadius: 14,
    padding: 16,
    borderWidth: 1,
    borderColor: '#334155',
    minHeight: 180,
  },
  logHeaderRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 10,
  },
  clearLogsText: {
    color: '#38bdf8',
    fontSize: 12,
    fontWeight: '600',
  },
  logScrollWrapper: {
    maxHeight: 160,
  },
  emptyLogsText: {
    color: '#475569',
    fontSize: 12,
    textAlign: 'center',
    marginTop: 40,
  },
  logLine: {
    flexDirection: 'row',
    marginBottom: 6,
    alignItems: 'flex-start',
  },
  logTime: {
    color: '#64748b',
    fontSize: 11,
    fontFamily: 'monospace',
    marginRight: 6,
  },
  logInfoText: {
    color: '#e2e8f0',
    fontSize: 11,
    flex: 1,
  },
  logErrorText: {
    color: '#f87171',
    fontSize: 11,
    fontWeight: '600',
    flex: 1,
  },
});
```

---

← [ย้อนกลับแบบทดสอบ: 03-quiz.md](./03-quiz.md) | [กลับหน้าสารบัญหลัก (Course Index)](../README.md) | [สิ้นสุดหลักสูตรการเรียนรู้](../README.md) →
