# ปฏิบัติการบทที่ 10 การสร้างแอปพลิเคชันซิงก์ข้อมูลสินค้าโปรดด้วย Supabase CRUD

ปฏิบัติการนี้มุ่งฝึกทักษะการเชื่อมต่อแอปพลิเคชันเข้ากับฐานข้อมูลคลาวด์ Supabase โดยผู้เรียนจะได้ออกแบบและพัฒนาแอปพลิเคชันสมุดจดสินค้าที่ต้องการและรายการโปรดออนไลน์ (Supabase Wishlist Manager) ซึ่งรองรับการพิมพ์บันทึกชื่อสินค้าและราคา การดึงรายการสินค้ามาแสดงผลบนหน้าจอ การกดสัญลักษณ์หัวใจเพื่อสลับสถานะรายการโปรด และการกดลบรายการออกจากระบบ โดยทุกขั้นตอนจะซิงก์ข้อมูลประสานกับตารางฐานข้อมูล PostgreSQL บนเซิร์ฟเวอร์ Supabase แบบเรียลไทม์

---

## 1) วัตถุประสงค์การเรียนรู้
1.1) สามารถตั้งค่าและลงทะเบียนใช้งาน `@supabase/supabase-js` ร่วมกับตัวแปรสภาพแวดล้อมในไฟล์ `.env` ได้สำเร็จ
1.2) สามารถพัฒนาฟังก์ชันสำหรับสืบค้นและดึงข้อมูลแถวตารางจากคลาวด์มาแสดงผลในคอมโพเนนต์ `FlatList` ได้ถูกต้อง
1.3) สามารถสร้างแบบฟอร์มรับข้อมูลและส่งบันทึกแถวข้อมูลใหม่ขึ้นสู่ตารางบนคลาวด์ได้สำเร็จ
1.4) สามารถเขียนคำสั่งแก้ไขค่าคอลัมน์และคำสั่งลบข้อมูลร่วมกับตัวกรอง `.eq()` ได้อย่างแม่นยำ
1.5) สามารถจัดการตัวบ่งชี้สถานะการโหลดและรับมือข้อผิดพลาดจากการสื่อสารเครือข่ายฐานข้อมูลได้ถูกต้อง

---

## 2) โจทย์และข้อกำหนดปฏิบัติการ

ผู้เรียนต้องจัดสร้างโครงสร้างไฟล์ของโครงการประกอบด้วย 3 ส่วนหลัก ได้แก่ ไฟล์ `.env` ที่รากของโครงการสำหรับเก็บตัวแปร `EXPO_PUBLIC_SUPABASE_URL` และ `EXPO_PUBLIC_SUPABASE_ANON_KEY` ไฟล์ `lib/supabase.ts` สำหรับสร้างและส่งออกอินสแตนซ์เชื่อมต่อ Supabase Client และไฟล์ `app/index.tsx` สำหรับพัฒนาส่วนติดต่อผู้ใช้และคำสั่งจัดการข้อมูลสินค้าโปรดครบทั้ง 4 กระบวนการ (CRUD)

### โครงสร้างตารางฐานข้อมูลบน Supabase

ก่อนเริ่มเขียนโปรแกรมฝั่งแอปพลิเคชัน ผู้เรียนต้องเข้าไปที่เมนู SQL Editor หรือ Table Editor บนแผงควบคุมของ Supabase เพื่อสร้างตารางชื่อ `wishlist` ที่ประกอบด้วยคอลัมน์หลักจำนวน 5 คอลัมน์ ได้แก่ คอลัมน์ `id` ชนิดข้อมูล `int8` แบบสร้างรหัสลำดับอัตโนมัติสำหรับทำหน้าที่เป็นคีย์หลัก (Primary Key) คอลัมน์ `title` ชนิดข้อมูล `text` สำหรับเก็บชื่อสินค้าที่ต้องการ คอลัมน์ `price` ชนิดข้อมูล `numeric` สำหรับเก็บราคาสินค้า คอลัมน์ `is_favorite` ชนิดข้อมูล `boolean` โดยกำหนดค่าเริ่มต้นเป็น `false` สำหรับเก็บสถานะความชื่นชอบพิเศษ และคอลัมน์ `created_at` ชนิดข้อมูล `timestamptz` โดยกำหนดค่าเริ่มต้นเป็น `now()` สำหรับบันทึกวันและเวลาที่สร้างรายการ

### เงื่อนไขการจัดการข้อมูลในแอปพลิเคชัน

2.1) การโหลดข้อมูลเริ่มต้น ให้ดึงข้อมูลจากตาราง `wishlist` ทั้งหมดมาแสดงผลโดยเรียงลำดับตามวันเวลาที่สร้างล่าสุดขึ้นก่อน
2.2) การบันทึกรายการใหม่ ให้สร้างแบบฟอร์มรับชื่อสินค้าและราคา เมื่อส่งข้อมูลสำเร็จให้นำออบเจกต์แถวล่าสุดที่ได้รับกลับมาจาก Supabase แทรกไว้ด้านบนสุดของรายการในสถานะหน้าจอทันที
2.3) การสลับสถานะรายการโปรด เมื่อแตะที่สัญลักษณ์รูปหัวใจให้ส่งคำสั่งอัปเดตสลับค่าบูลีนของคอลัมน์ `is_favorite` เฉพาะรหัสไอดีของรายการนั้นบนคลาวด์พร้อมปรับปรุงการแสดงผลบนหน้าจอ
2.4) การลบรายการ เมื่อแตะที่สัญลักษณ์ถังขยะและยืนยันการลบ ให้ส่งคำสั่งลบแถวข้อมูลนั้นออกจากฐานข้อมูลและคัดกรองรายการดังกล่าวออกจากสถานะรายการบนหน้าจอแอปพลิเคชัน

---

## 3) ขั้นตอนการลงมือปฏิบัติ

### ขั้นตอนที่ 1 ติดตั้งคลังไลบรารีและกำหนดตัวแปรสภาพแวดล้อม

1) เปิดเทอร์มินัลในโฟลเดอร์โครงการแล้วรันคำสั่งติดตั้งไลบรารีหลักสำหรับเชื่อมต่อฐานข้อมูล

```bash
npm install @supabase/supabase-js react-native-url-polyfill
```

2) สร้างไฟล์ `.env` ไว้ที่โฟลเดอร์รากของโครงการแล้วกำหนดค่าตัวแปรสภาพแวดล้อม `EXPO_PUBLIC_SUPABASE_URL` และ `EXPO_PUBLIC_SUPABASE_ANON_KEY` โดยนำค่า Project URL และรหัส Anon Key จากแผงควบคุมของโครงการบน Supabase มาใส่ให้ถูกต้อง

### ขั้นตอนที่ 2 แนวทางการตั้งค่าโมดูลไคลเอนต์ใน `lib/supabase.ts`
สร้างไฟล์ `lib/supabase.ts` โดยนำเข้า `'react-native-url-polyfill/auto'` ไว้ที่บรรทัดแรกสุดของไฟล์ จากนั้นนำเข้าฟังก์ชัน `createClient` จาก `@supabase/supabase-js` อ่านค่าตัวแปรสภาพแวดล้อมทั้งสองรายการจาก `process.env` แล้วส่งออกตัวแปร `supabase` ที่สร้างจาก `createClient` เพื่อให้หน้าจออื่นนำเข้าไปเรียกใช้งานได้สะดวก

### ขั้นตอนที่ 3 แนวทางการพัฒนากระบวนการจัดการข้อมูลเชื่อมโยง Supabase
ภายในไฟล์ `app/index.tsx` ให้พัฒนาฟังก์ชันอะซิงโครนัสทั้ง 4 กระบวนการตามคำใบ้ต่อไปนี้
1) การดึงข้อมูลเริ่มต้น เรียก `supabase.from('wishlist').select('*').order('created_at', { ascending: false })` เมื่อไม่มีข้อผิดพลาดให้นำ `data` มาบันทึกลงในสถานะรายการเพื่อแสดงผลผ่าน `<FlatList>`
2) การเพิ่มรายการใหม่ แปลงค่าราคาจากข้อความเป็นตัวเลขด้วย `parseFloat()` แล้วเรียก `.insert([{ title, price, is_favorite: false }]).select()` เพื่อให้ฐานข้อมูลคืนค่าแถวที่เพิ่งสร้างกลับมาสำหรับนำไปแทรกไว้ลำดับแรกของสถานะรายการบนหน้าจอ
3) การสลับสถานะรายการโปรด เรียก `.update({ is_favorite: !currentStatus }).eq('id', itemId)` เพื่อสลับค่าบูลีนเฉพาะแถวที่ตรงกับรหัสสินค้า
4) การลบรายการ เรียก `.delete().eq('id', itemId)` หลังจากผู้ใช้ยืนยันผ่าน `Alert.alert` แล้วใช้เมธอด `.filter()` คัดรายการที่ถูกลบออกจากสถานะบนหน้าจอทันที

---

## 4. โค้ดเฉลยฉบับสมบูรณ์ (Complete Solution)

ผู้เรียนสามารถนำโค้ดอินเทอร์เฟซ Wishlist ฉบับสมบูรณ์ชุดนี้บันทึกใส่ลงในไฟล์ `app/index.tsx` เพื่อสั่งทำงานและซิงก์ฐานข้อมูลออนไลน์แบบเรียลไทม์กับโครงการ Supabase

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
  Keyboard 
} from 'react-native';
import { supabase } from '../lib/supabase';

// โครงสร้างประเภทข้อมูล Wishlist
interface WishItem {
  id: number;
  title: string;
  price: number;
  is_favorite: boolean;
  created_at: string;
}

export default function SupabaseWishlistManager() {
  const [wishlist, setWishlist] = useState<WishItem[]>([]);
  const [title, setTitle] = useState('');
  const [price, setPrice] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // 1. เรียกดึงข้อมูลตารางตอนเริ่มต้นเปิดแอป
  useEffect(() => {
    fetchWishlist();
  }, []);

  // 2. ฟังก์ชัน READ: ค้นหาข้อมูลสินค้าทั้งหมด
  const fetchWishlist = async () => {
    try {
      setIsLoading(true);
      const { data, error } = await supabase
        .from('wishlist')
        .select('*')
        .order('created_at', { ascending: false });

      if (error) {
        throw error;
      }
      setWishlist(data || []);
    } catch (error: any) {
      Alert.alert('เกิดข้อผิดพลาด', error.message || 'ไม่สามารถโหลดข้อมูลคลาวด์ได้');
    } finally {
      setIsLoading(false);
    }
  };

  // 3. ฟังก์ชัน CREATE: บันทึกข้อมูลสินค้าแถวใหม่
  const handleAddItem = async () => {
    const parsedPrice = parseFloat(price);
    
    if (!title.trim() || isNaN(parsedPrice)) {
      Alert.alert('ข้อมูลไม่ครบ', 'กรุณาระบุชื่อสินค้าและราคาให้ถูกต้อง');
      return;
    }

    try {
      setIsSubmitting(true);
      Keyboard.dismiss();

      // ยิงข้อมูลขึ้นคลาวด์ตาราง wishlist
      const { data, error } = await supabase
        .from('wishlist')
        .insert([
          { 
            title: title.trim(), 
            price: parsedPrice, 
            is_favorite: false 
          }
        ])
        .select();

      if (error) {
        throw error;
      }

      // พ่วงข้อมูลใหม่ต่อหน้าสุดของลิสต์บนจอ
      if (data && data.length > 0) {
        setWishlist([data[0], ...wishlist]);
        setTitle('');
        setPrice('');
        Alert.alert('สำเร็จ!', 'บันทึกรายการโปรดของคุณเรียบร้อย');
      }
    } catch (error: any) {
      Alert.alert('บันทึกไม่สำเร็จ', error.message || 'เกิดข้อขัดข้องในการซิงก์ข้อมูล');
    } finally {
      setIsSubmitting(false);
    }
  };

  // 4. ฟังก์ชัน UPDATE: อัปเดตสลับสถานะความชอบสินค้าโปรด (Favorite status)
  const handleToggleFavorite = async (itemId: number, currentStatus: boolean) => {
    try {
      const { error } = await supabase
        .from('wishlist')
        .update({ is_favorite: !currentStatus })
        .eq('id', itemId);

      if (error) {
        throw error;
      }

      // อัปเดตสเตตบนหน้าจอทันทีเพื่อแสดงสีหัวใจที่สลับตามจริง
      setWishlist(
        wishlist.map((item) => 
          item.id === itemId ? { ...item, is_favorite: !currentStatus } : item
        )
      );
    } catch (error: any) {
      Alert.alert('แก้ไขข้อมูลล้มเหลว', error.message);
    }
  };

  // 5. ฟังก์ชัน DELETE: ถอดรายการสินค้าทิ้ง
  const handleDeleteItem = async (itemId: number) => {
    Alert.alert(
      'ยืนยันการลบ',
      'คุณแน่ใจหรือไม่ว่าต้องการนำรายการโน้ตนี้ออกถาวร?',
      [
        { text: 'ยกเลิก', style: 'cancel' },
        { 
          text: 'ลบทิ้ง', 
          style: 'destructive',
          onPress: async () => {
            try {
              const { error } = await supabase
                .from('wishlist')
                .delete()
                .eq('id', itemId);

              if (error) {
                throw error;
              }

              // กรองลบไอดีออกจากหน้าจอ
              setWishlist(wishlist.filter((item) => item.id !== itemId));
            } catch (error: any) {
              Alert.alert('ไม่สามารถลบข้อมูลได้', error.message);
            }
          }
        }
      ]
    );
  };

  return (
    <SafeAreaView style={styles.safeArea}>
      <View style={styles.container}>
        
        {/* หัวข้อแดชบอร์ด */}
        <View style={styles.header}>
          <Text style={styles.headerTitle}>🛒 Supabase Wishlist</Text>
          <Text style={styles.headerSubtitle}>จัดการความต้องการซิงก์คลาวด์เรียลไทม์</Text>
        </View>

        {/* แบบฟอร์มเพิ่มรายการสินค้าใหม่ */}
        <View style={styles.formCard}>
          <TextInput
            style={styles.input}
            placeholder="ชื่อสินค้าที่อยากได้ (เช่น iPhone 16)..."
            placeholderTextColor="#64748b"
            value={title}
            onChangeText={setTitle}
          />
          <TextInput
            style={styles.input}
            placeholder="ระบุราคาสินค้า (บาท)..."
            placeholderTextColor="#64748b"
            value={price}
            onChangeText={setPrice}
            keyboardType="numeric"
          />
          
          {isSubmitting ? (
            <ActivityIndicator size="small" color="#38bdf8" style={styles.spinner} />
          ) : (
            <TouchableOpacity style={styles.submitButton} onPress={handleAddItem}>
              <Text style={styles.submitButtonText}>➕ บันทึกข้อมูลขึ้นคลาวด์</Text>
            </TouchableOpacity>
          )}
        </View>

        {/* รายการแสดงผล Wishlist */}
        <View style={styles.listSection}>
          <View style={styles.listHeader}>
            <Text style={styles.listTitle}>ของที่คุณอยากได้</Text>
            <TouchableOpacity onPress={fetchWishlist} disabled={isLoading}>
              <Text style={styles.refreshText}>{isLoading ? 'กำลังซิงก์...' : '🔄 รีเฟรชฐานข้อมูล'}</Text>
            </TouchableOpacity>
          </View>

          {isLoading ? (
            <View style={styles.centerLoading}>
              <ActivityIndicator size="large" color="#38bdf8" />
              <Text style={styles.loadingText}>กำลังดึงข้อมูลตารางสินค้าโปรด...</Text>
            </View>
          ) : (
            <FlatList
              data={wishlist}
              keyExtractor={(item) => item.id.toString()}
              renderItem={({ item }) => (
                <View style={styles.itemCard}>
                  <View style={styles.itemInfo}>
                    <Text style={styles.itemTitle}>{item.title}</Text>
                    <Text style={styles.itemPrice}>฿{item.price.toLocaleString()}</Text>
                  </View>
                  
                  {/* ปุ่มเปลี่ยนสถานะ Favorite และปุ่มลบ */}
                  <View style={styles.actionRow}>
                    <TouchableOpacity 
                      onPress={() => handleToggleFavorite(item.id, item.is_favorite)}
                      style={styles.actionIcon}
                    >
                      <Text style={styles.heartText}>{item.is_favorite ? '❤️' : '🤍'}</Text>
                    </TouchableOpacity>

                    <TouchableOpacity 
                      onPress={() => handleDeleteItem(item.id)}
                      style={styles.actionIcon}
                    >
                      <Text style={styles.trashText}>🗑️</Text>
                    </TouchableOpacity>
                  </View>
                </View>
              )}
              ListEmptyComponent={
                <View style={styles.emptyContainer}>
                  <Text style={styles.emptyText}>ไม่มีข้อมูลสินค้าในตารางของคุณขณะนี้</Text>
                </View>
              }
            />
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
    padding: 16,
  },
  header: {
    alignItems: 'center',
    marginVertical: 10,
  },
  headerTitle: {
    fontSize: 22,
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
    marginBottom: 20,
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
  submitButton: {
    backgroundColor: '#38bdf8',
    borderRadius: 8,
    height: 44,
    justifyContent: 'center',
    alignItems: 'center',
    marginTop: 4,
  },
  submitButtonText: {
    color: '#0f172a',
    fontWeight: 'bold',
    fontSize: 14,
  },
  spinner: {
    paddingVertical: 10,
  },
  listSection: {
    flex: 1,
  },
  listHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 12,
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
    marginTop: 8,
    fontSize: 13,
  },
  itemCard: {
    flexDirection: 'row',
    backgroundColor: '#1e293b',
    borderRadius: 12,
    padding: 14,
    borderWidth: 1,
    borderColor: '#334155',
    marginBottom: 10,
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  itemInfo: {
    flex: 1,
  },
  itemTitle: {
    color: '#ffffff',
    fontWeight: 'bold',
    fontSize: 15,
    textTransform: 'capitalize',
  },
  itemPrice: {
    color: '#10b981',
    fontWeight: 'bold',
    fontSize: 13,
    marginTop: 4,
  },
  actionRow: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  actionIcon: {
    marginLeft: 16,
    padding: 6,
  },
  heartText: {
    fontSize: 18,
  },
  trashText: {
    fontSize: 16,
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

← [ย้อนกลับแบบทดสอบ 03-quiz.md](./03-quiz.md) | [กลับหน้าสารบัญหลัก (Course Index)](../README.md) | [ศึกษาบทเรียนถัดไป บทที่ 11](../chapter-11-camera-imagepicker/) →
