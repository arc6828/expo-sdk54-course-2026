# ปฏิบัติการบทที่ 12 การสร้างระบบยืนยันตัวตนด้วย Supabase Auth และ Secure Store

ปฏิบัติการนี้มุ่งฝึกทักษะการพัฒนาระบบสมัครสมาชิกและเข้าสู่ระบบด้วยอีเมลและรหัสผ่านผ่านบริการคลาวด์ Supabase Auth บนอุปกรณ์พกพา โดยผู้เรียนจะได้ออกแบบและพัฒนาแอปพลิเคชันสมุดบันทึกส่วนตัวนิรภัย (Secure Personal Diary) ซึ่งประกอบด้วยระบบตรวจสอบความถูกต้องของข้อมูลนำเข้า การรับโทเค็นยืนยันตัวตนมาเข้ารหัสจัดเก็บในระดับฮาร์ดแวร์ด้วยไลบรารี `expo-secure-store` ตลอดจนการศึกษาแนวทางการแยกโครงสร้างจัดการสถานะผู้ใช้ส่วนกลางด้วย `useContext` สำหรับต่อยอดสู่แอปพลิเคชันขนาดใหญ่

---

## 1) วัตถุประสงค์การเรียนรู้
1.1) สามารถติดตั้งและตั้งค่าโครงการ Expo SDK 54 ให้จัดเก็บโทเค็นเซสชันของ Supabase Auth ลงในพื้นที่เข้ารหัสระดับฮาร์ดแวร์ด้วย `expo-secure-store` ได้สำเร็จ
1.2) สามารถพัฒนาแบบฟอร์มรับข้อมูลพร้อมตรรกะตรวจสอบรูปแบบอีเมลและความยาวรหัสผ่านได้ถูกต้องตามมาตรฐาน
1.3) สามารถเรียกใช้เมธอด `signUp` และ `signInWithPassword` เพื่อจัดการการลงทะเบียนและยืนยันตัวตนผู้ใช้งานกับระบบคลาวด์ได้สำเร็จ
1.4) สามารถประยุกต์ใช้ `onAuthStateChange` ร่วมกับสถานะภายในคอมโพเนนต์เพื่อสลับการแสดงผลระหว่างหน้าเข้าสู่ระบบและหน้าแผงควบคุมหลักได้สำเร็จ
1.5) สามารถอธิบายโครงสร้างการยกระดับระบบจัดการเซสชันไปสู่สถาปัตยกรรมแบ่งปันสถานะส่วนกลางด้วย `useContext` ได้อย่างถูกต้อง

---

## 2) โจทย์และข้อกำหนดปฏิบัติการ

ผู้เรียนต้องจัดวางโครงสร้างไฟล์หลักของโครงการประกอบด้วย ไฟล์ `.env` สำหรับเก็บค่า `EXPO_PUBLIC_SUPABASE_URL` และ `EXPO_PUBLIC_SUPABASE_ANON_KEY` ไฟล์ `lib/supabase.ts` สำหรับตั้งค่า Supabase Client ให้เชื่อมต่อผ่านตัวแปลง `expo-secure-store` และไฟล์ `app/index.tsx` สำหรับควบคุมแบบฟอร์มสมัครสมาชิก การเข้าสู่ระบบ และหน้าแดชบอร์ดสมุดบันทึกส่วนตัว

### รายละเอียดเงื่อนไขการทำงานของแอปพลิเคชัน

2.1) การตรวจสอบความถูกต้องของแบบฟอร์ม ช่องรหัสผ่านต้องมีความยาวไม่น้อยกว่า 6 ตัวอักษร และช่องอีเมลต้องมีรูปแบบสอดคล้องกับนิพจน์ปรกติ (Regular Expression) ของที่อยู่อีเมลมาตรฐาน หากข้อมูลยังไม่ผ่านเกณฑ์ให้ปิดการกดปุ่มคำสั่งและแสดงข้อความแจ้งเตือนใต้แบบฟอร์ม
2.2) กระบวนการสมัครสมาชิก เมื่อกดปุ่มสมัครสมาชิกให้ส่งคำขอสร้างบัญชีผู้ใช้ใหม่ไปยัง Supabase Auth และแสดงกล่องข้อความแจ้งเตือนยืนยันผลการลงทะเบียน
2.3) กระบวนการเข้าสู่ระบบและการคงอยู่ของเซสชัน เมื่อเข้าสู่ระบบสำเร็จให้สลับหน้าจอไปยังหน้าสมุดบันทึกส่วนตัวทันที และเมื่อปิดแอปพลิเคชันแล้วเปิดใหม่อีกครั้ง ระบบต้องกู้คืนสถานะโทเค็นที่เก็บไว้ใน `expo-secure-store` เพื่อนำผู้ใช้งานเข้าสู่หน้าสมุดบันทึกโดยอัตโนมัติโดยไม่ต้องป้อนรหัสผ่านซ้ำ
2.4) การดักจับและรายงานข้อผิดพลาด ให้ตรวจสอบข้อผิดพลาดที่ส่งกลับมาจาก Supabase API เช่น กรณีรหัสผ่านไม่ถูกต้องหรืออีเมลซ้ำ แล้วนำมาแสดงผลเป็นกรอบข้อความแจ้งเตือนบนหน้าจออย่างชัดเจน

---

## 3) ขั้นตอนการลงมือปฏิบัติ

### ขั้นตอนที่ 1 ติดตั้งไลบรารีจัดเก็บข้อมูลนิรภัย

เปิดเทอร์มินัลในโฟลเดอร์โครงการแล้วรันคำสั่งติดตั้งแพ็คเกจสำหรับเข้ารหัสข้อมูลระดับอุปกรณ์

```bash
npx expo install expo-secure-store
```

### ขั้นตอนที่ 2 แนวทางการตั้งค่า Supabase Client ร่วมกับ Secure Store Adapter
1) สร้างหรือปรับปรุงไฟล์ `lib/supabase.ts` โดยนำเข้า `'react-native-url-polyfill/auto'` ฟังก์ชัน `createClient` จาก `@supabase/supabase-js` และโมดูล `SecureStore` จาก `expo-secure-store`
2) สร้างออบเจกต์ตัวแปลง `ExpoSecureStoreAdapter` ที่กำหนดเมธอด `getItem`, `setItem` และ `removeItem` ให้เชื่อมโยงไปยังฟังก์ชัน `SecureStore.getItemAsync`, `SecureStore.setItemAsync` และ `SecureStore.deleteItemAsync` ตามลำดับ
3) ส่งออบเจกต์ตัวแปลงดังกล่าวเข้าไปในตัวเลือก `auth.storage` ของฟังก์ชัน `createClient` พร้อมตั้งค่า `autoRefreshToken` เป็น `true`, `persistSession` เป็น `true` และ `detectSessionInUrl` เป็น `false`

### ขั้นตอนที่ 3 แนวทางการจัดการสถานะเซสชันและการสลับหน้าจอใน `app/index.tsx`
1) ใช้ `useEffect` เรียก `supabase.auth.getSession()` เพื่อตรวจสอบเซสชันเดิมที่เข้ารหัสเก็บไว้ในเครื่องตอนเปิดแอปพลิเคชัน ควบคู่กับการลงทะเบียน `supabase.auth.onAuthStateChange()` เพื่ออัปเดตตัวแปรสถานะ `session` แบบเรียลไทม์เมื่อมีการเข้าหรือออกจากระบบ
2) เขียนตรรกะตรวจสอบรูปแบบอีเมลและความยาวรหัสผ่านขั้นต่ำ 6 ตัวอักษร ผูกปุ่มสมัครสมาชิกเข้ากับ `supabase.auth.signUp({ email, password })` และผูกปุ่มเข้าสู่ระบบเข้ากับ `supabase.auth.signInWithPassword({ email, password })` โดยตรวจสอบออบเจกต์ `error` ที่ตอบกลับมาเพื่อแสดงข้อความแจ้งเตือนอย่างชัดเจน และสลับเรนเดอร์หน้าแดชบอร์ดสมุดบันทึกพร้อมปุ่ม `supabase.auth.signOut()` ทันทีเมื่อตรวจพบค่า `session`

---

## 4. โค้ดเฉลยฉบับสมบูรณ์ (Complete Solution)

รหัสซอร์สโค้ดฉบับสมบูรณ์นี้ทำงานในไฟล์ `app/index.tsx` โดยจะจัดการระบบสมัครสมาชิก เข้าระบบ สลับหน้าจอ และบันทึกโทเค็นความปลอดภัยอย่างครบถ้วนจบในไฟล์เดียว

```tsx
import React, { useState, useEffect } from 'react';
import { 
  StyleSheet, 
  Text, 
  View, 
  TextInput, 
  TouchableOpacity, 
  ActivityIndicator, 
  Alert, 
  SafeAreaView, 
  KeyboardAvoidingView, 
  Platform, 
  Keyboard, 
  TouchableWithoutFeedback 
} from 'react-native';
import { supabase } from '../lib/supabase';

export default function SecureDiaryAuthApp() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  
  const [session, setSession] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  // 1. ตรวจสอบสแกนหาประวัติล็อกอินเดิมที่เก็บไว้ใน Secure Store
  useEffect(() => {
    supabase.auth.getSession().then(({ data: { session } }) => {
      setSession(session);
      setIsLoading(false);
    });

    // ดักฟังการอัปเดตสเตตัสล็อกอิน/ล็อกเอาต์
    const { data: { subscription } } = supabase.auth.onAuthStateChange((_event, session) => {
      setSession(session);
      setErrorMessage(null); // เคลียร์ข้อความแจ้งเตือนข้อผิดพลาดเก่า
    });

    return () => subscription.unsubscribe();
  }, []);

  // 2. ตรวจสอบความถูกต้องฟอร์ม (Validation Rules)
  const isEmailValid = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
  const isPasswordValid = password.length >= 6;
  const isFormReady = isEmailValid && isPasswordValid;

  // 3. ฟังก์ชันลงทะเบียนสมัครสมาชิก (Sign Up)
  const handleSignUp = async () => {
    if (!isFormReady) return;
    try {
      setIsSubmitting(true);
      setErrorMessage(null);
      Keyboard.dismiss();

      const { data, error } = await supabase.auth.signUp({
        email: email.trim(),
        password: password,
      });

      if (error) throw error;

      Alert.alert(
        'สมัครสมาชิกสำเร็จ!',
        'ระบบส่งอีเมลยืนยันตัวตนไปยังที่อยู่ของท่านแล้ว (กรุณาเช็คอินบ็อกซ์หรือโฟลเดอร์สแปม)',
        [{ text: 'ตกลง' }]
      );
      // เคลียร์ฟิลด์รหัสผ่าน
      setPassword('');
    } catch (error: any) {
      setErrorMessage(error.message || 'เกิดข้อผิดพลาดในการลงทะเบียน');
    } finally {
      setIsSubmitting(false);
    }
  };

  // 4. ฟังก์ชันเข้าสู่ระบบ (Sign In)
  const handleSignIn = async () => {
    if (!isFormReady) return;
    try {
      setIsSubmitting(true);
      setErrorMessage(null);
      Keyboard.dismiss();

      const { error } = await supabase.auth.signInWithPassword({
        email: email.trim(),
        password: password,
      });

      if (error) throw error;
      
      // เมื่อล็อกอินผ่าน onAuthStateChange จะดักสลับหน้าจอให้อัตโนมัติ
    } catch (error: any) {
      setErrorMessage(error.message || 'รหัสผ่านหรืออีเมลไม่ถูกต้อง');
    } finally {
      setIsSubmitting(false);
    }
  };

  // 5. ออกจากระบบ (Sign Out)
  const handleSignOut = async () => {
    try {
      setIsLoading(true);
      await supabase.auth.signOut();
    } catch (error) {
      Alert.alert('ข้อผิดพลาด', 'ไม่สามารถลงชื่อออกจากระบบได้');
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color="#38bdf8" />
        <Text style={styles.loadingText}>กำลังตรวจสอบสิทธิ์เข้าระบบ...</Text>
      </View>
    );
  }

  // --- แผงการเรนเดอร์สลับ UI (Conditional Rendering) ---
  if (session) {
    // 1. หน้าจอหลักเมื่อเข้าสู่ระบบได้สำเร็จ (Secure Diary Dashboard)
    return (
      <SafeAreaView style={styles.safeArea}>
        <View style={styles.dashboardContainer}>
          <View style={styles.headerBlock}>
            <Text style={styles.dashboardTitle}>🔒 Secure Diary</Text>
            <Text style={styles.userEmailLabel}>ผู้ใช้: {session.user.email}</Text>
          </View>

          {/* กล่องบันทึกข้อมูลส่วนตัวจำลอง */}
          <View style={styles.diaryContentCard}>
            <Text style={styles.diaryCardHeader}>📝 บันทึกลับสุดยอดประจำวัน</Text>
            <Text style={styles.diaryCardBody}>
              "วันนี้เราได้ศึกษาความแตกต่างระหว่าง Authentication และ Authorization สำเร็จ รวมถึงการเปลี่ยนไปใช้ expo-secure-store แทนคีย์ plain text ข้อมูลทั้งหมดถูกป้องกันอย่างแน่นหนาแล้วบนระบบคลาวด์..."
            </Text>
            <Text style={styles.securityBadge}>🛡️ เข้ารหัสด้วย Keystore/Keychain</Text>
          </View>

          <TouchableOpacity style={styles.signOutBtn} onPress={handleSignOut}>
            <Text style={styles.signOutBtnText}>🚪 ลงชื่อออกจากระบบ</Text>
          </TouchableOpacity>
        </View>
      </SafeAreaView>
    );
  }

  // 2. หน้าจอแบบฟอร์มยืนยันตนเมื่อยังไม่มีเซสชัน (Login & Register Interface)
  return (
    <SafeAreaView style={styles.safeArea}>
      <TouchableWithoutFeedback onPress={Keyboard.dismiss}>
        <KeyboardAvoidingView 
          behavior={Platform.OS === 'ios' ? 'padding' : 'height'} 
          style={styles.keyboardAvoid}
        >
          <View style={styles.loginContainer}>
            
            {/* หัวข้อล็อกอิน */}
            <View style={styles.loginHeader}>
              <Text style={styles.loginTitle}>🗝️ Private Vault</Text>
              <Text style={styles.loginSubtitle}>กรุณาเข้าสู่ระบบด้วยอีเมลส่วนตัวเพื่อเปิดไดอารี่ลับ</Text>
            </View>

            {/* แผงแสดงข้อผิดพลาด */}
            {errorMessage && (
              <View style={styles.errorAlertBox}>
                <Text style={styles.errorAlertText}>⚠️ {errorMessage}</Text>
              </View>
            )}

            {/* ช่องกรอกข้อมูล */}
            <View style={styles.formCard}>
              <Text style={styles.inputTitle}>อีเมล (Email Address)</Text>
              <TextInput
                style={styles.input}
                placeholder="กรอกอีเมล (เช่น user@email.com)..."
                placeholderTextColor="#64748b"
                value={email}
                onChangeText={setEmail}
                keyboardType="email-address"
                autoCapitalize="none"
              />

              <Text style={styles.inputTitle}>รหัสผ่าน (Password - ขั้นต่ำ 6 ตัวอักษร)</Text>
              <TextInput
                style={styles.input}
                placeholder="กรอกรหัสผ่านปลอดภัย..."
                placeholderTextColor="#64748b"
                value={password}
                onChangeText={setPassword}
                secureTextEntry
                autoCapitalize="none"
              />

              {/* ข้อแนะนำการพิมพ์ฟอร์ม */}
              {!isFormReady && (email.length > 0 || password.length > 0) && (
                <Text style={styles.formWarningText}>
                  * รูปแบบอีเมลต้องถูกต้อง และรหัสผ่านต้องมีความยาวอย่างน้อย 6 ตัวอักษร
                </Text>
              )}

              {isSubmitting ? (
                <ActivityIndicator size="small" color="#38bdf8" style={styles.spinner} />
              ) : (
                <View style={styles.actionButtonGroup}>
                  <TouchableOpacity 
                    style={[styles.btn, styles.signInBtn, !isFormReady && styles.disabledBtn]} 
                    onPress={handleSignIn}
                    disabled={!isFormReady}
                  >
                    <Text style={styles.btnText}>🔑 เข้าสู่ระบบ</Text>
                  </TouchableOpacity>

                  <TouchableOpacity 
                    style={[styles.btn, styles.signUpBtn, !isFormReady && styles.disabledBtn]} 
                    onPress={handleSignUp}
                    disabled={!isFormReady}
                  >
                    <Text style={styles.signUpBtnText}>📝 สมัครสมาชิก</Text>
                  </TouchableOpacity>
                </View>
              )}
            </View>
          </View>
        </KeyboardAvoidingView>
      </TouchableWithoutFeedback>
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
    backgroundColor: '#0f172a',
  },
  loadingText: {
    color: '#94a3b8',
    marginTop: 12,
    fontSize: 14,
  },
  keyboardAvoid: {
    flex: 1,
  },
  loginContainer: {
    flex: 1,
    padding: 24,
    justifyContent: 'center',
  },
  loginHeader: {
    alignItems: 'center',
    marginBottom: 24,
  },
  loginTitle: {
    fontSize: 26,
    fontWeight: 'bold',
    color: '#ffffff',
  },
  loginSubtitle: {
    fontSize: 13,
    color: '#94a3b8',
    textAlign: 'center',
    marginTop: 8,
    lineHeight: 18,
  },
  errorAlertBox: {
    backgroundColor: '#ef444422',
    borderWidth: 1,
    borderColor: '#ef4444',
    padding: 12,
    borderRadius: 8,
    marginBottom: 16,
  },
  errorAlertText: {
    color: '#f87171',
    fontSize: 12,
    fontWeight: '600',
  },
  formCard: {
    backgroundColor: '#1e293b',
    borderRadius: 16,
    padding: 20,
    borderWidth: 1,
    borderColor: '#334155',
  },
  inputTitle: {
    color: '#cbd5e1',
    fontSize: 12,
    fontWeight: '600',
    marginBottom: 6,
    marginTop: 10,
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
  formWarningText: {
    color: '#fbbf24',
    fontSize: 11,
    marginTop: 4,
    marginBottom: 10,
    lineHeight: 16,
  },
  actionButtonGroup: {
    marginTop: 14,
  },
  btn: {
    borderRadius: 8,
    height: 44,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 10,
  },
  signInBtn: {
    backgroundColor: '#38bdf8',
  },
  signUpBtn: {
    backgroundColor: 'transparent',
    borderWidth: 1,
    borderColor: '#38bdf8',
  },
  disabledBtn: {
    backgroundColor: '#475569',
    borderColor: '#475569',
    opacity: 0.4,
  },
  btnText: {
    color: '#0f172a',
    fontWeight: 'bold',
    fontSize: 14,
  },
  signUpBtnText: {
    color: '#38bdf8',
    fontWeight: 'bold',
    fontSize: 14,
  },
  spinner: {
    paddingVertical: 12,
  },
  // ส่วนสไตล์หน้าจอ Dashboard
  dashboardContainer: {
    flex: 1,
    padding: 24,
    justifyContent: 'space-between',
  },
  headerBlock: {
    alignItems: 'center',
    marginTop: 20,
  },
  dashboardTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#ffffff',
  },
  userEmailLabel: {
    fontSize: 13,
    color: '#10b981',
    marginTop: 6,
    fontWeight: '600',
    backgroundColor: '#065f4633',
    paddingVertical: 4,
    paddingHorizontal: 12,
    borderRadius: 12,
  },
  diaryContentCard: {
    backgroundColor: '#1e293b',
    borderRadius: 16,
    padding: 20,
    borderWidth: 1,
    borderColor: '#334155',
    marginVertical: 40,
  },
  diaryCardHeader: {
    color: '#ffffff',
    fontWeight: 'bold',
    fontSize: 15,
    marginBottom: 10,
  },
  diaryCardBody: {
    color: '#94a3b8',
    fontSize: 13,
    lineHeight: 22,
  },
  securityBadge: {
    color: '#10b981',
    fontSize: 11,
    fontWeight: '600',
    marginTop: 15,
  },
  signOutBtn: {
    backgroundColor: '#ef4444',
    borderRadius: 8,
    height: 46,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 20,
  },
  signOutBtnText: {
    color: '#ffffff',
    fontWeight: 'bold',
    fontSize: 14,
  },
});
```

---

## 5. การต่อยอดสู่สถาปัตยกรรมหลายหน้าจอด้วย AuthContext

หลังจากผู้เรียนพัฒนาโค้ดแบบหน้าเดียวสำเร็จเรียบร้อยแล้ว ในการขยายแอปพลิเคชันสู่ระบบที่มีหลายหน้าจอในระบบ Expo Router สามารถประยุกต์ใช้แนวทาง `useContext` ในการแบ่งปันเซสชันล็อกอินข้ามคอมโพเนนต์ตามตัวอย่างต่อไปนี้

### ไฟล์ที่ 1 จัดทำ Provider ใน `context/AuthContext.tsx`

```tsx
import React, { createContext, useState, useEffect, useContext } from 'react';
import { supabase } from '../lib/supabase';
import { Session, User } from '@supabase/supabase-js';

interface AuthContextType {
  session: Session | null;
  user: User | null;
  isLoading: boolean;
  signOut: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType>({
  session: null,
  user: null,
  isLoading: true,
  signOut: async () => {}
});

export const AuthProvider = ({ children }: { children: React.ReactNode }) => {
  const [session, setSession] = useState<Session | null>(null);
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    supabase.auth.getSession().then(({ data: { session } }) => {
      setSession(session);
      setUser(session ? session.user : null);
      setIsLoading(false);
    });

    const { data: { subscription } } = supabase.auth.onAuthStateChange((_event, session) => {
      setSession(session);
      setUser(session ? session.user : null);
      setIsLoading(false);
    });

    return () => subscription.unsubscribe();
  }, []);

  const signOut = async () => {
    await supabase.auth.signOut();
  };

  return (
    <AuthContext.Provider value={{ session, user, isLoading, signOut }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
```

### ไฟล์ที่ 2 ดักจับสิทธิ์การเข้าถึงหน้าจอใน `app/_layout.tsx`

```tsx
import React, { useEffect } from 'react';
import { Slot, useRouter, useSegments } from 'expo-router';
import { AuthProvider, useAuth } from '../context/AuthContext';
import { ActivityIndicator, View } from 'react-native';

function InitialLayout() {
  const { session, isLoading } = useAuth();
  const segments = useSegments();
  const router = useRouter();

  useEffect(() => {
    if (isLoading) return;

    // เช็คว่าหน้าจอที่จะเข้าอยู่ในกรอบกลุ่มล็อกอินหรือไม่
    const inAuthGroup = segments[0] === '(auth)';

    if (!session && !inAuthGroup) {
      // หากไม่มีเซสชันและไม่ได้อยู่หน้าล็อกอิน ให้นำทางผู้ใช้ไปหน้าล็อกอิน
      router.replace('/(auth)/login');
    } else if (session && inAuthGroup) {
      // หากมีเซสชันและยังอยู่หน้าล็อกอิน ให้นำทางข้ามไปหน้าแดชบอร์ดหลัก
      router.replace('/(app)/dashboard');
    }
  }, [session, isLoading, segments]);

  if (isLoading) {
    return (
      <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center' }}>
        <ActivityIndicator size="large" />
      </View>
    );
  }

  return <Slot />;
}

export default function RootLayout() {
  return (
    <AuthProvider>
      <InitialLayout />
    </AuthProvider>
  );
}
```

---

← [ย้อนกลับแบบทดสอบ 03-quiz.md](./03-quiz.md) | [กลับหน้าสารบัญหลัก (Course Index)](../README.md) | [ศึกษาบทเรียนถัดไป บทที่ 13](../chapter-13-debugging-eas-build/) →
