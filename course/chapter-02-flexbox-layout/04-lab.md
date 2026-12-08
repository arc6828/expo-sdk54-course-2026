# ปฏิบัติการบทที่ 2 การจัดเลย์เอาต์หน้าจอแดชบอร์ดจำลองด้วย Flexbox

ปฏิบัติการนี้มุ่งเน้นการฝึกทักษะประยุกต์ใช้ระบบ Flexbox ในการออกแบบโครงสร้างและจัดวางองค์ประกอบบนหน้าจอแอปพลิเคชันจริง โดยจำลองส่วนติดต่อผู้ใช้ของแอปพลิเคชันแดชบอร์ดควบคุมสมาร์ทโฮม (Smart Home Dashboard Mockup) ผ่านคอมโพเนนต์พื้นฐาน `View` และ `Text`

---

## 1) วัตถุประสงค์การเรียนรู้
1.1) สามารถใช้คุณสมบัติ `flexDirection` ในการจัดวางวัตถุทั้งในแนวแกนตั้งและแกนนอนได้ตามข้อกำหนด
1.2) สามารถใช้คุณสมบัติ `justifyContent` และ `alignItems` ในการกระจายพื้นที่ว่างและจัดตำแหน่งวัตถุได้อย่างถูกต้อง
1.3) สามารถใช้งานคุณสมบัติ `flexWrap` และ `gap` เพื่อสร้างโครงสร้างตารางเมนูขนาด 2 คูณ 2 ได้สำเร็จ
1.4) สามารถจัดลำดับโครงสร้างและประกาศชุดสไตล์ชีทแยกส่วนด้วยเมธอด `StyleSheet.create` ได้อย่างเป็นระบบ

---

## 2) โจทย์และข้อกำหนดปฏิบัติการ (Requirements)
ผู้เรียนต้องเขียนซอร์สโค้ดเพื่อสร้างหน้าจอแดชบอร์ดจำลองลงในไฟล์ `app/index.tsx` ภายหลังจากการรีเซ็ตโครงสร้างโครงการเริ่มต้นแล้ว โดยแบ่งโครงสร้างเลย์เอาต์ออกเป็น 4 ส่วนหลักตามแผนผังจำลองต่อไปนี้

```text
+------------------------------------------+
|  [Header Bar] (Title & Notification Dot) |
+------------------------------------------+
|  [Status Summary Card] (Full Width)      |
+------------------------------------------+
|  [2x2 Menu Grid Block]                  |
|  - [Menu 1 (47%)]    - [Menu 2 (47%)]    |
|  - [Menu 3 (47%)]    - [Menu 4 (47%)]    |
+------------------------------------------+
|  [Footer Navigation Bar]                 |
+------------------------------------------+
```

### รายละเอียดเงื่อนไขการจัดสไตล์
2.1) กำหนดสีพื้นหลังหลักของหน้าจอแอปพลิเคชันเป็นโทนสีเทาดำเข้ม (`#0f172a`)
2.2) จัดวางแถบส่วนหัว (Header Bar) ให้เรียงตัวแนวนอนด้วย `flexDirection: 'row'` และกระจายองค์ประกอบชิดขอบซ้ายและขวาด้วย `justifyContent: 'space-between'` โดยฝั่งซ้ายแสดงชื่อแอปพลิเคชัน "HOME CONTROL" และฝั่งขวาแสดงจุดสัญลักษณ์วงกลมสีเขียวพร้อมข้อความสถานะออนไลน์
2.3) ออกแบบการ์ดสรุปสถานะ (Status Summary Card) ให้มีความกว้างเต็มพื้นที่หน้าจอ มีมุมโค้งมน ใช้สีพื้นหลังโทน Slate (`#1e293b`) และแสดงข้อมูลอุณหภูมิห้องโดยรวมพร้อมข้อความแจ้งสถานะการทำงานของระบบปรับอากาศ
2.4) สร้างตารางบล็อกเมนูย่อยแบบ 2 คูณ 2 (Menu Grid) โดยกำหนดให้ปุ่มเมนูทั้ง 4 รายการมีความกว้างชิ้นละ `'47%'` ของพื้นที่ จัดการการขึ้นแถวใหม่ด้วย `flexWrap: 'wrap'` เว้นช่องไฟระหว่างบล็อกด้วย `gap: 16` และกำหนดสีพื้นหลังแต่ละบล็อกให้แตกต่างกันตามหมวดหมู่อุปกรณ์
2.5) จัดวางแถบนำทางส่วนท้าย (Footer Navigation Bar) ให้ชิดขอบด้านล่างของหน้าจอ โดยแสดงรายการเมนูจำลอง 3 รายการเรียงตามแนวนอนและกระจายระยะห่างให้เท่ากันทุกส่วนด้วย `justifyContent: 'space-evenly'`

---

## 3) ขั้นตอนการลงมือปฏิบัติ (Step-by-Step Tutorial)

### ขั้นตอนที่ 1 การเตรียมโปรเจคเริ่มต้น
ตรวจสอบความพร้อมของไฟล์ `app/index.tsx` ในโครงการ หากมีซอร์สโค้ดเดิมค้างอยู่ให้เตรียมแทนที่ใหม่ พร้อมทั้งเปิดเซิร์ฟเวอร์นักพัฒนาด้วยคำสั่ง `npx expo start` เพื่อรอตรวจสอบผลลัพธ์บนสมาร์ทโฟนหรือโปรแกรมจำลองระบบปฏิบัติการ

---

### ขั้นตอนที่ 2 การเขียนโค้ดแบ่งโครงสร้างหลัก (Layout Partitioning)
คัดลอกโครงสร้างคอมโพเนนต์เริ่มต้นด้านล่างนี้ไปวางในไฟล์ `app/index.tsx` เพื่อแบ่งส่วนประกอบหลักทั้ง 4 ส่วนของหน้าจอแดชบอร์ดและวิเคราะห์ลำดับชั้นของกล่องคอนเทนเนอร์

```tsx
import { StyleSheet, Text, View } from 'react-native';

export default function SmartHomeDashboard() {
  return (
    <View style={styles.container}>
      
      {/* 1. Header Bar */}
      <View style={styles.header}>
        <Text style={styles.headerText}>HOME CONTROL</Text>
        <View style={styles.statusContainer}>
          <View style={styles.statusDot} />
          <Text style={styles.statusDotText}>ONLINE</Text>
        </View>
      </View>

      {/* 2. Status Summary Card */}
      <View style={styles.statusCard}>
        <Text style={styles.cardTitle}>อุณหภูมิห้องโดยรวม</Text>
        <Text style={styles.cardValue}>24°C</Text>
        <Text style={styles.cardStatus}>ระบบปรับอากาศกำลังทำงานระดับปกติ</Text>
      </View>

      {/* 3. 2x2 Menu Grid Block */}
      <View style={styles.menuGrid}>
        
        {/* บล็อกเมนู 1 */}
        <View style={[styles.menuItem, { backgroundColor: '#ea580c' }]}>
          <Text style={styles.menuEmoji}>💡</Text>
          <Text style={styles.menuText}>ห้องนั่งเล่น</Text>
        </View>

        {/* บล็อกเมนู 2 */}
        <View style={[styles.menuItem, { backgroundColor: '#2563eb' }]}>
          <Text style={styles.menuEmoji}>🔒</Text>
          <Text style={styles.menuText}>ความปลอดภัย</Text>
        </View>

        {/* บล็อกเมนู 3 */}
        <View style={[styles.menuItem, { backgroundColor: '#16a34a' }]}>
          <Text style={styles.menuEmoji}>🔌</Text>
          <Text style={styles.menuText}>เครื่องใช้ไฟฟ้า</Text>
        </View>

        {/* บล็อกเมนู 4 */}
        <View style={[styles.menuItem, { backgroundColor: '#db2777' }]}>
          <Text style={styles.menuEmoji}>🎵</Text>
          <Text style={styles.menuText}>เครื่องเสียง</Text>
        </View>

      </View>

      {/* 4. Footer Navigation Bar */}
      <View style={styles.footer}>
        <Text style={styles.footerItemActive}>หน้าหลัก</Text>
        <Text style={styles.footerItem}>อุปกรณ์</Text>
        <Text style={styles.footerItem}>ตั้งค่า</Text>
      </View>

    </View>
  );
}

const styles = StyleSheet.create({
  // ให้ผู้เรียนระบุสไตล์ชีทสำหรับจัดแนวทาง Flexbox ที่ขั้นตอนถัดไป
});
```

---

### ขั้นตอนที่ 3 การระบุสไตล์และคลาสการจัดตำแหน่งด้วย Flexbox
เพิ่มชุดคำสั่งตกแต่งรูปแบบลงในเมธอด `StyleSheet.create` บริเวณส่วนท้ายของไฟล์ `app/index.tsx` เพื่อกำหนดขนาดและจัดตำแหน่งกล่องทั้งหมดให้ตรงตามข้อกำหนดของปฏิบัติการ

```tsx
const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0f172a', // ธีมพื้นหลัง Dark Mode Slate
    paddingTop: 60,            // เว้นหลบหน้าจอด้านบน
    paddingHorizontal: 20,
    justifyContent: 'space-between', // ช่วยดึงส่วนหัว ตัวเนื้อหา และส่วนท้ายแยกชิดขอบห่างจากกัน
    paddingBottom: 20,
  },
  header: {
    flexDirection: 'row',        // เรียงแนวนอน
    justifyContent: 'space-between', // ดึงหัวหนังสือชิดซ้าย จุดเขียวชิดขวา
    alignItems: 'center',        // จัดวัตถุกึ่งกลางแนวแกนรอง (แนวตั้ง)
    borderBottomWidth: 1,
    borderColor: '#1e293b',
    paddingBottom: 12,
  },
  headerText: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#ffffff',
    letterSpacing: 1,
  },
  statusContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
  },
  statusDot: {
    width: 8,
    height: 8,
    borderRadius: 4,             // ทำสัญลักษณ์วงกลมสมบูรณ์
    backgroundColor: '#22c55e',  // สีเขียวนีออน
  },
  statusDotText: {
    color: '#22c55e',
    fontSize: 12,
    fontWeight: 'bold',
  },
  statusCard: {
    backgroundColor: '#1e293b',
    borderRadius: 16,
    padding: 20,
    width: '100%',
    borderWidth: 1,
    borderColor: '#334155',
    marginVertical: 10,
  },
  cardTitle: {
    color: '#94a3b8',
    fontSize: 14,
    marginBottom: 4,
  },
  cardValue: {
    color: '#ffffff',
    fontSize: 32,
    fontWeight: 'bold',
    marginBottom: 4,
  },
  cardStatus: {
    color: '#38bdf8',
    fontSize: 12,
  },
  menuGrid: {
    flexDirection: 'row',        // จัดวัตถุลูกวางแนวนอน
    flexWrap: 'wrap',            // ถ้าวัตถุเกินความกว้าง ให้ตัดขึ้นแถวใหม่
    gap: 16,                     // เว้นระยะขอบรอบทุกด้าน
    justifyContent: 'space-between', // ผลักสัดส่วนเมนูสองฝั่งให้ออกชิดขอบ
    marginVertical: 10,
  },
  menuItem: {
    width: '47%',                // ความกว้างกล่องต่อชิ้น (แบ่งคู่ได้ 2 บล็อกพอดีและเหลือที่เว้น gap)
    height: 110,
    borderRadius: 16,
    padding: 16,
    justifyContent: 'space-between', // ช่วยดึง Emoji อยู่บน ชื่อข้อความอยู่ข้างล่าง
  },
  menuEmoji: {
    fontSize: 28,
  },
  menuText: {
    color: '#ffffff',
    fontWeight: 'bold',
    fontSize: 16,
  },
  footer: {
    flexDirection: 'row',
    justifyContent: 'space-evenly', // กระจายพื้นที่ว่างแบ่งเท่า ๆ กันระหว่าง 3 ปุ่มเมนู
    backgroundColor: '#1e293b',
    paddingVertical: 14,
    borderRadius: 24,
    borderWidth: 1,
    borderColor: '#334155',
  },
  footerItem: {
    color: '#64748b',
    fontWeight: 'bold',
  },
  footerItemActive: {
    color: '#38bdf8',            // ปรับสีเมนูแรกเป็นสีฟ้านีออนแสดงการแอ็คทีฟหน้าปัจจุบัน
    fontWeight: 'bold',
  },
});
```

---

### ขั้นตอนที่ 4 การทดสอบการทำงานและปรับเปลี่ยนพฤติกรรมเลย์เอาต์ (Experiment)
บันทึกไฟล์ซอร์สโค้ดและสังเกตผลลัพธ์หน้าจอแดชบอร์ดจำลองบนอุปกรณ์ทดสอบ จากนั้นทดลองปรับเปลี่ยนค่าคุณสมบัติเพื่อศึกษาผลกระทบต่อเลย์เอาต์ตามลำดับต่อไปนี้
1) ทดลองเปลี่ยนค่า `flexDirection: 'row'` ภายในคลาสสไตล์ `menuGrid` ให้เป็น `'column'` แล้วสังเกตการเปลี่ยนแปลงทิศทางการเรียงตัวของบล็อกเมนูทั้ง 4 รายการ
2) ทดลองปรับลดค่า `gap: 16` ในตารางเมนูลงเหลือ `8` หรือแยกกำหนดเป็น `rowGap` และ `columnGap` เพื่อเปรียบเทียบระยะห่างระหว่างแถวและคอลัมน์

---

## 4. โค้ดเฉลยฉบับสมบูรณ์ (Complete Solution)
ผู้เรียนสามารถคัดลอกโค้ดโครงสร้างที่รวมคอมโพเนนต์และสไตล์ชีทเข้าด้วยกันฉบับสมบูรณ์ด้านล่างนี้ ไปใส่แทนที่ในไฟล์ `app/index.tsx` เพื่อตรวจสอบการแสดงผลหน้าจอแดชบอร์ดควบคุมสมาร์ทโฮมที่ถูกต้อง:

```tsx
import { StyleSheet, Text, View } from 'react-native';

export default function SmartHomeDashboard() {
  return (
    <View style={styles.container}>
      
      {/* 1. Header Bar */}
      <View style={styles.header}>
        <Text style={styles.headerText}>HOME CONTROL</Text>
        <View style={styles.statusContainer}>
          <View style={styles.statusDot} />
          <Text style={styles.statusDotText}>ONLINE</Text>
        </View>
      </View>

      {/* 2. Status Summary Card */}
      <View style={styles.statusCard}>
        <Text style={styles.cardTitle}>อุณหภูมิห้องโดยรวม</Text>
        <Text style={styles.cardValue}>24°C</Text>
        <Text style={styles.cardStatus}>ระบบปรับอากาศกำลังทำงานระดับปกติ</Text>
      </View>

      {/* 3. 2x2 Menu Grid Block */}
      <View style={styles.menuGrid}>
        
        {/* บล็อกเมนู 1 */}
        <View style={[styles.menuItem, { backgroundColor: '#ea580c' }]}>
          <Text style={styles.menuEmoji}>💡</Text>
          <Text style={styles.menuText}>ห้องนั่งเล่น</Text>
        </View>

        {/* บล็อกเมนู 2 */}
        <View style={[styles.menuItem, { backgroundColor: '#2563eb' }]}>
          <Text style={styles.menuEmoji}>🔒</Text>
          <Text style={styles.menuText}>ความปลอดภัย</Text>
        </View>

        {/* บล็อกเมนู 3 */}
        <View style={[styles.menuItem, { backgroundColor: '#16a34a' }]}>
          <Text style={styles.menuEmoji}>🔌</Text>
          <Text style={styles.menuText}>เครื่องใช้ไฟฟ้า</Text>
        </View>

        {/* บล็อกเมนู 4 */}
        <View style={[styles.menuItem, { backgroundColor: '#db2777' }]}>
          <Text style={styles.menuEmoji}>🎵</Text>
          <Text style={styles.menuText}>เครื่องเสียง</Text>
        </View>

      </View>

      {/* 4. Footer Navigation Bar */}
      <View style={styles.footer}>
        <Text style={styles.footerItemActive}>หน้าหลัก</Text>
        <Text style={styles.footerItem}>อุปกรณ์</Text>
        <Text style={styles.footerItem}>ตั้งค่า</Text>
      </View>

    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0f172a', // ธีมพื้นหลัง Dark Mode Slate
    paddingTop: 60,            // เว้นหลบหน้าจอด้านบน
    paddingHorizontal: 20,
    justifyContent: 'space-between', // ช่วยดึงส่วนหัว ตัวเนื้อหา และส่วนท้ายแยกชิดขอบห่างจากกัน
    paddingBottom: 20,
  },
  header: {
    flexDirection: 'row',        // เรียงแนวนอน
    justifyContent: 'space-between', // ดึงหัวหนังสือชิดซ้าย จุดเขียวชิดขวา
    alignItems: 'center',        // จัดวัตถุกึ่งกลางแนวแกนรอง (แนวตั้ง)
    borderBottomWidth: 1,
    borderColor: '#1e293b',
    paddingBottom: 12,
  },
  headerText: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#ffffff',
    letterSpacing: 1,
  },
  statusContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
  },
  statusDot: {
    width: 8,
    height: 8,
    borderRadius: 4,             // ทำสัญลักษณ์วงกลมสมบูรณ์
    backgroundColor: '#22c55e',  // สีเขียวนีออน
  },
  statusDotText: {
    color: '#22c55e',
    fontSize: 12,
    fontWeight: 'bold',
  },
  statusCard: {
    backgroundColor: '#1e293b',
    borderRadius: 16,
    padding: 20,
    width: '100%',
    borderWidth: 1,
    borderColor: '#334155',
    marginVertical: 10,
  },
  cardTitle: {
    color: '#94a3b8',
    fontSize: 14,
    marginBottom: 4,
  },
  cardValue: {
    color: '#ffffff',
    fontSize: 32,
    fontWeight: 'bold',
    marginBottom: 4,
  },
  cardStatus: {
    color: '#38bdf8',
    fontSize: 12,
  },
  menuGrid: {
    flexDirection: 'row',        // จัดวัตถุลูกวางแนวนอน
    flexWrap: 'wrap',            // ถ้าวัตถุเกินความกว้าง ให้ตัดขึ้นแถวใหม่
    gap: 16,                     // เว้นระยะขอบรอบทุกด้าน
    justifyContent: 'space-between', // ผลักสัดส่วนเมนูสองฝั่งให้ออกชิดขอบ
    marginVertical: 10,
  },
  menuItem: {
    width: '47%',                // ความกว้างกล่องต่อชิ้น (แบ่งคู่ได้ 2 บล็อกพอดีและเหลือที่เว้น gap)
    height: 110,
    borderRadius: 16,
    padding: 16,
    justifyContent: 'space-between', // ช่วยดึง Emoji อยู่บน ชื่อข้อความอยู่ข้างล่าง
  },
  menuEmoji: {
    fontSize: 28,
  },
  menuText: {
    color: '#ffffff',
    fontWeight: 'bold',
    fontSize: 16,
  },
  footer: {
    flexDirection: 'row',
    justifyContent: 'space-evenly', // กระจายพื้นที่ว่างแบ่งเท่า ๆ กันระหว่าง 3 ปุ่มเมนู
    backgroundColor: '#1e293b',
    paddingVertical: 14,
    borderRadius: 24,
    borderWidth: 1,
    borderColor: '#334155',
  },
  footerItem: {
    color: '#64748b',
    fontWeight: 'bold',
  },
  footerItemActive: {
    color: '#38bdf8',            // ปรับสีเมนูแรกเป็นสีฟ้านีออนแสดงการแอ็คทีฟหน้าปัจจุบัน
    fontWeight: 'bold',
  },
});
```

---

← [ย้อนกลับแบบทดสอบ 03-quiz.md](./03-quiz.md) | [กลับหน้าสารบัญหลัก (Course Index)](../README.md) | [ศึกษาบทเรียนถัดไป บทที่ 3](../chapter-03-core-components/) →
