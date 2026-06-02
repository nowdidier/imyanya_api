import {initializeApp} from "https://www.gstatic.com/firebasejs/9.9.3/firebase-app.js";
import {
    getFirestore,
} from "https://www.gstatic.com/firebasejs/9.9.3/firebase-firestore.js";

const firebaseConfig = {
  apiKey: "AIzaSyDRckjiQT6r5iW8LGbDWfJrbPuJDATQQ0k",
  authDomain: "imyanyabackend.firebaseapp.com",
  projectId: "imyanyabackend",
  storageBucket: "imyanyabackend.firebasestorage.app",
  messagingSenderId: "139891808970",
  appId: "1:139891808970:web:a6b0a4a29c1d9d71a67233",
  measurementId: "G-7QX55S7B8X",
  databaseURL: 'https://imyanyabackend-default-rtdb.firebaseio.com/',
};

// Initialize Firebase
const app = initializeApp(firebaseConfig);
const db = getFirestore(app);

export default db;