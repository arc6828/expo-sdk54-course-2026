# บทที่ 12 ระบบยืนยันตัวตนและการเข้าถึงข้อมูลด้วย Supabase Authentication

การพัฒนาแอปพลิเคชันมือถือที่มีการจัดการข้อมูลส่วนบุคคลและการจำกัดสิทธิ์เฉพาะเจ้าของบัญชีจำเป็นต้องอาศัยกลไกยืนยันตัวตนที่มีความมั่นคงปลอดภัยสูง บทเรียนนี้นำเสนอการเชื่อมโยงบริการหลังบ้านของ Supabase Authentication เข้ากับแอปพลิเคชัน Expo SDK 54 ครอบคลุมตั้งแต่การสมัครสมาชิกและเข้าสู่ระบบด้วยอีเมล การดักจับสถานะเซสชันแบบเรียลไทม์ การเข้ารหัสจัดเก็บโทเค็นความปลอดภัยระดับฮาร์ดแวร์ด้วยไลบรารี expo-secure-store ไปจนถึงการจัดโครงสร้างแชร์สถานะผู้ใช้ข้ามหน้าจอด้วย React Context API

---

## 12.1 แนวคิดระบบยืนยันตัวตนและการจัดการสิทธิ์การเข้าถึงข้อมูล

ในการออกแบบสถาปัตยกรรมความมั่นคงปลอดภัยของซอฟต์แวร์มีแนวคิดพื้นฐาน 2 ส่วนที่ทำงานสอดประสานกันแต่มีบทบาทหน้าที่แตกต่างกันอย่างชัดเจน (Supabase, 2024)

1) การยืนยันตัวตน (Authentication) คือกระบวนการพิสูจน์ความถูกต้องว่าผู้ใช้งานเป็นบุคคลตามที่กล่าวอ้างจริง เช่น การตรวจสอบอีเมลและรหัสผ่าน เมื่อตรวจสอบผ่านเกณฑ์แล้วเซิร์ฟเวอร์จะออกโทเค็นรับรองตัวตนรูปแบบ JSON Web Token (JWT) ส่งกลับมาให้ฝั่งไคลเอนต์
2) การอนุญาตสิทธิ์ (Authorization) คือกระบวนการตรวจสอบขอบเขตสิทธิ์ว่าผู้ใช้งานที่ผ่านการยืนยันตัวตนแล้วสามารถเข้าถึงหรือแก้ไขทรัพยากรใดได้บ้าง เช่น ผู้ใช้งานทั่วไปสามารถอ่านและแก้ไขได้เฉพาะแถวข้อมูลของตนเองโดยทำงานร่วมกับกฎความปลอดภัย RLS ของฐานข้อมูล PostgreSQL

สำหรับระบบยืนยันตัวตนบนอุปกรณ์พกพา แอปพลิเคชันฝั่งไคลเอนต์จะได้รับทั้ง Access Token และ Refresh Token จากระบบคลาวด์มาจัดเก็บไว้ในเครื่อง เพื่อใช้แนบไปกับส่วนหัวของคำขอ API ทุกครั้งในการยืนยันสิทธิ์เข้าถึงข้อมูลส่วนตัว

---

## 12.2 สถาปัตยกรรมระบบของ Supabase Auth และบริการ GoTrue API

ระบบยืนยันตัวตนของ Supabase พัฒนาต่อยอดจากบริการจัดการบัญชีแบบโอเพนซอร์สที่ชื่อว่า GoTrue API ซึ่งทำหน้าที่บริหารจัดการตารางสมาชิกและออกใบรับรองโทเค็นอยู่เบื้องหลัง (Supabase, 2024) โดยรองรับรูปแบบการพิสูจน์ตัวตนหลากหลายช่องทาง ทั้งการใช้อีเมลคู่กับรหัสผ่าน การส่งลิงก์ยืนยันเข้าสู่อีเมลโดยตรง (Magic Link) ตลอดจนการเชื่อมต่อผู้ให้บริการภายนอกตามมาตรฐาน OAuth เช่น บัญชี Google หรือ Apple

เนื้อหาในบทเรียนนี้มุ่งเน้นรูปแบบการยืนยันตัวตนด้วยอีเมลและรหัสผ่าน (Email and Password Authentication) ซึ่งเป็นกลไกพื้นฐานสำคัญที่สุด โดยแอปพลิเคชันจะสื่อสารกับเซิร์ฟเวอร์ GoTrue โดยตรงผ่านชุดคำสั่งของ Supabase Client SDK

---

## 12.3 การสร้างฟังก์ชันสมัครสมาชิกและเข้าสู่ระบบด้วยอีเมลและรหัสผ่าน

กระบวนการจัดการบัญชีผู้ใช้งานขั้นพื้นฐานประกอบด้วยการลงทะเบียนสร้างบัญชีใหม่และการลงชื่อเข้าใช้งานระบบผ่านเมธอดอะซิงโครนัสของออบเจกต์ `supabase.auth` (Supabase, 2024)

### 1) การสมัครสมาชิกใหม่ (Sign Up)

เมธอด `signUp` รับพารามิเตอร์เป็นออบเจกต์ที่บรรจุพร็อพเพอร์ตี้ `email` และ `password` เพื่อส่งข้อมูลไปสร้างระเบียนบัญชีผู้ใช้รายใหม่บนเซิร์ฟเวอร์ของ Supabase

```typescript
const handleSignUp = async () => {
  const { data, error } = await supabase.auth.signUp({
    email: 'user@example.com',
    password: 'securepassword123',
  });
  
  if (error) {
    console.error('สมัครสมาชิกขัดข้อง:', error.message);
  } else {
    console.log('สร้างบัญชีสำเร็จแล้ว:', data.user);
  }
};
```

### 2) การลงชื่อเข้าใช้งาน (Sign In)

เมธอด `signInWithPassword` รับค่าอีเมลและรหัสผ่านของผู้ใช้งานเพื่อตรวจสอบความถูกต้องกับฐานข้อมูลสมาชิกและดึงข้อมูลเซสชันพร้อมโทเค็นปัจจุบันกลับมาใช้งาน

```typescript
const handleSignIn = async () => {
  const { data, error } = await supabase.auth.signInWithPassword({
    email: 'user@example.com',
    password: 'securepassword123',
  });

  if (error) {
    console.error('ล็อกอินไม่ผ่าน:', error.message);
  } else {
    console.log('เข้าสู่ระบบสำเร็จ:', data.session);
  }
};
```

---

## 12.4 การจัดการเซสชันผู้ใช้และตัวดักจับสถานะผ่าน onAuthStateChange

เพื่อให้แอปพลิเคชันรับทราบการเปลี่ยนแปลงสถานะของผู้ใช้อย่างต่อเนื่องทั้งในจังหวะเข้าสู่ระบบ ต่ออายุโทเค็น หรือออกจากระบบ ผู้พัฒนาสามารถใช้เมธอดดักฟังเหตุการณ์เซสชันชื่อ `onAuthStateChange()` ซึ่งทำงานในลักษณะสตรีมรับข้อมูล (Subscription Stream) โดยจะเรียกฟังก์ชันตอบกลับทุกครั้งที่เกิดเหตุการณ์เปลี่ยนแปลงสถานะ เช่น `INITIAL_SESSION`, `SIGNED_IN`, `SIGNED_OUT` หรือ `TOKEN_REFRESHED`

### ตัวอย่างการควบคุมสถานะเซสชันภายในคอมโพเนนต์หลัก

ผู้พัฒนาสามารถใช้ Hook `useState` เก็บค่าเซสชันปัจจุบันควบคู่กับการใช้ `useEffect` ดักฟังเหตุการณ์เพื่อสลับหน้าจอแสดงผลภายในคอมโพเนนต์เดียวได้อย่างกระชับดังตัวอย่างต่อไปนี้

```tsx
import React, { useState, useEffect } from 'react';
import { View, Text, ActivityIndicator } from 'react-native';
import { supabase } from '../lib/supabase';

export default function RootScreen() {
  const [session, setSession] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // 1. ดึงเซสชันเริ่มต้นที่อาจค้างอยู่ออกมาดูก่อน
    supabase.auth.getSession().then(({ data: { session } }) => {
      setSession(session);
      setIsLoading(false);
    });

    // 2. สมัครรับสัญญาณคอยฟังเมื่อสเตตล็อกอินขยับเปลี่ยน
    const { data: { subscription } } = supabase.auth.onAuthStateChange((_event, session) => {
      setSession(session);
    });

    // 3. คืนค่าแรมยกเลิกสมัครสตรีมเมื่อคอมโพเนนต์ถูกถอดถอน
    return () => {
      subscription.unsubscribe();
    };
  }, []);

  if (isLoading) {
    return <ActivityIndicator size="large" />;
  }

  // ทำ Conditional Rendering สลับหน้าแบบตรงไปตรงมา
  return session ? <Dashboard session={session} /> : <LoginForm />;
}
```

---

## 12.5 การรักษาความปลอดภัยระดับอุปกรณ์ด้วยไลบรารี expo-secure-store

ในการตั้งค่าทั่วไปของโครงการขนาดเล็ก ผู้พัฒนามักกำหนดให้ Supabase Client จัดเก็บโทเค็นเซสชันไว้ใน `AsyncStorage` แต่แนวทางดังกล่าวมีจุดอ่อนสำคัญด้านความมั่นคงปลอดภัย เนื่องจาก `AsyncStorage` บันทึกข้อมูลในรูปแบบข้อความธรรมดาที่ไม่ได้เข้ารหัส (Plaintext) หากอุปกรณ์พกพาถูกดัดแปลงสิทธิ์ระดับรากเช่นการทำ Root หรือ Jailbreak ผู้ไม่หวังดีจะสามารถเข้าถึงไฟล์โทเค็นเพื่อนำไปสวมสิทธิ์บัญชีผู้ใช้งานได้ทันที

ดังนั้น มาตรฐานการพัฒนาแอปพลิเคชันระดับใช้งานจริงจึงกำหนดให้จัดเก็บโทเค็นความลับไว้ในพื้นที่นิรภัยที่เข้ารหัสด้วยฮาร์ดแวร์ของระบบปฏิบัติการ ได้แก่ Keychain บนระบบ iOS และ Keystore บนระบบ Android ผ่านการเรียกใช้ไลบรารี `expo-secure-store` (Expo, 2024)

### 1) การติดตั้งไลบรารีจัดเก็บข้อมูลนิรภัย

```bash
npx expo install expo-secure-store
```

### 2) การสร้างออบเจกต์ตัวแปลงเชื่อมต่อ Supabase Client

ผู้พัฒนาสามารถสร้างออบเจกต์ที่ทำหน้าที่เป็นตัวแปลงการจัดเก็บข้อมูล (Storage Adapter) แล้วส่งเข้าไปในการตั้งค่าเริ่มต้นของฟังก์ชัน `createClient` เพื่อบังคับให้โมดูลยืนยันตัวตนบันทึกโทเค็นลงในพื้นที่นิรภัยของเครื่องโดยอัตโนมัติ (Supabase, 2024)

```typescript
import 'react-native-url-polyfill/auto';
import { createClient } from '@supabase/supabase-js';
import * as SecureStore from 'expo-secure-store';

// 1. สร้างคลาสจัดการ Secure Store Adapter
const ExpoSecureStoreAdapter = {
  getItem: (key: string) => {
    return SecureStore.getItemAsync(key);
  },
  setItem: (key: string, value: string) => {
    return SecureStore.setItemAsync(key, value);
  },
  removeItem: (key: string) => {
    return SecureStore.deleteItemAsync(key);
  },
};

const supabaseUrl = process.env.EXPO_PUBLIC_SUPABASE_URL || '';
const supabaseAnonKey = process.env.EXPO_PUBLIC_SUPABASE_ANON_KEY || '';

// 2. ประกาศเชื่อมโดยส่ง adapter เข้าไปใน config
export const supabase = createClient(supabaseUrl, supabaseAnonKey, {
  auth: {
    storage: ExpoSecureStoreAdapter,
    autoRefreshToken: true,   // เปิดระบายโทเค็นใหม่ให้อัตโนมัติเบื้องหลัง
    persistSession: true,     // บังคับจำค่าเซสชันข้ามการเปิดปิดแอป
    detectSessionInUrl: false,
  },
});
```

---

## 12.6 การสร้าง AuthProvider และการจัดการสถานะผู้ใช้ด้วย useContext

แม้ว่าการจัดการสถานะเซสชันภายในคอมโพเนนต์เดียวจะมีความเรียบง่ายสำหรับแอปพลิเคชันขนาดเล็ก แต่เมื่อโครงสร้างแอปพลิเคชันขยายตัวจนประกอบด้วยหน้าจอจำนวนมาก เช่น หน้าข้อมูลส่วนตัว หน้าตั้งค่าระบบ และหน้าจัดการรายการข้อมูล การส่งต่อตัวแปรเซสชันผ่านพร็อพส์ลงไปยังคอมโพเนนต์ย่อยหลายลำดับชั้น (Prop Drilling) จะทำให้รหัสต้นฉบับซับซ้อนและยากต่อการบำรุงรักษา

แนวทางสถาปัตยกรรมที่เหมาะสมสำหรับการแก้ปัญหาดังกล่าวคือการแยกตรรกะตรวจสอบเซสชันออกมาสร้างเป็น `AuthContext` และ `AuthProvider` ด้วยกลไก React Context API เพื่อกระจายข้อมูลผู้ใช้และฟังก์ชันออกจากระบบให้ทุกหน้าจอสามารถเรียกใช้งานได้โดยตรง

### ตัวอย่างการสร้างโมดูล `context/AuthContext.tsx`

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
    // เช็คเซสชันเริ่มต้น
    supabase.auth.getSession().then(({ data: { session } }) => {
      setSession(session);
      setUser(session ? session.user : null);
      setIsLoading(false);
    });

    // ดักฟังการอัปเดตสเตตัสเซสชัน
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

// สร้าง Custom Hook เพื่อความสะดวกในการดึงข้อมูล
export const useAuth = () => useContext(AuthContext);
```

เมื่อห่อหุ้มโครงสร้างหลักของแอปพลิเคชันในไฟล์ `app/_layout.tsx` ด้วย `AuthProvider` เรียบร้อยแล้ว คอมโพเนนต์ย่อยในทุกหน้าจอจะสามารถดึงข้อมูลผู้ใช้ปัจจุบันหรือสั่งออกจากระบบได้ทันทีด้วยการเรียกใช้ Custom Hook เพียงบรรทัดเดียว

```tsx
const { user, signOut } = useAuth();
```

---

## 12.7 สรุปท้ายบทเรียน

ระบบความมั่นคงปลอดภัยของแอปพลิเคชันประกอบด้วยกระบวนการยืนยันตัวตน (Authentication) เพื่อพิสูจน์ว่าผู้ใช้งานเป็นใคร และการอนุญาตสิทธิ์ (Authorization) เพื่อกำหนดขอบเขตการเข้าถึงข้อมูล โดยบริการ Supabase Auth ขับเคลื่อนด้วยระบบ GoTrue API ที่รองรับการสมัครสมาชิกผ่านเมธอด `supabase.auth.signUp()` และการลงชื่อเข้าใช้ผ่านเมธอด `supabase.auth.signInWithPassword()` พร้อมส่งมอบโทเค็นกลับมาให้ฝั่งไคลเอนต์ใช้ยืนยันสิทธิ์ในการติดต่อฐานข้อมูล

ในฝั่งแอปพลิเคชันมือถือ ผู้พัฒนาสามารถติดตามการเปลี่ยนแปลงสถานะการเข้าสู่ระบบแบบเรียลไทม์ด้วยเมธอด `onAuthStateChange()` ควบคู่กับการสร้างตัวแปลงเชื่อมต่อเข้ากับไลบรารี `expo-secure-store` เพื่อเข้ารหัสจัดเก็บโทเค็นเซสชันไว้ในระบบฮาร์ดแวร์ Keychain และ Keystore แทนการใช้ `AsyncStorage` แบบไม่เข้ารหัส นอกจากนี้เมื่อต้องการพัฒนาแอปพลิเคชันที่มีหลายหน้าจอ การจัดโครงสร้างสถานะส่วนกลางด้วย `AuthProvider` และ `useContext` จะช่วยให้ทุกคอมโพเนนต์เข้าถึงข้อมูลเซสชันได้อย่างเป็นระเบียบและปลอดภัย

---

## 12.8 แหล่งข้อมูลอ้างอิง

* Expo. (2024). *SecureStore*. จาก https://docs.expo.dev/versions/v54.0.0/sdk/securestore/
* Supabase. (2024). *Supabase Auth with React Native*. จาก https://supabase.com/docs/guides/auth/auth-helpers/react-native
* Supabase. (2024). *Supabase JavaScript Auth API Reference*. จาก https://supabase.com/docs/reference/javascript/auth-signup
* Supabase. (2024). *User Management with Supabase*. จาก https://supabase.com/docs/guides/auth

---

← [ย้อนกลับแผนการสอน 01-lesson-plan.md](./01-lesson-plan.md) | [กลับหน้าสารบัญหลัก (Course Index)](../README.md) | [ทำแบบทดสอบถัดไป 03-quiz.md](./03-quiz.md) →
