import React, { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import api from '../../api';
import beepSound from '../../assets/audio/beep.mp3';
import {
  Camera,
  Users,
  UserCheck,
  UserX,
  Calendar,
  Clock,
  AlertCircle,
  CheckCircle2,
  RefreshCw,
  Video
} from 'lucide-react';

const StatCard = ({ icon: Icon, label, value, color, bgColor }) => (
  <div className="bg-white rounded-xl shadow-sm p-6 border border-surface-200">
    <div className="flex items-center justify-between mb-4">
      <div className={`p-3 rounded-lg ${bgColor}`}>
        <Icon className={`w-6 h-6 ${color}`} />
      </div>
      <span className={`text-2xl font-bold ${color}`}>{value}</span>
    </div>
    <p className="text-surface-500 text-sm font-medium">{label}</p>
  </div>
);

const PresensiMataKuliah = () => {
  const { subjectCode, pertemuan, kelasId } = useParams();
  const navigate = useNavigate();

  // State
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [subjectData, setSubjectData] = useState(null);
  const [kelasMataKuliahData, setKelasMataKuliahData] = useState(null);
  const [attendanceList, setAttendanceList] = useState([]);
  const [stats, setStats] = useState({ total: 0, hadir: 0, alpha: 0 });
  const [cameraFrame, setCameraFrame] = useState(null);
  const [isScanning, setIsScanning] = useState(false);
  const [recognitionResult, setRecognitionResult] = useState(null);
  const [selectedDate, setSelectedDate] = useState('');

  // Refs
  const isMountedRef = useRef(true);
  const intervalRef = useRef(null);
  const audioRef = useRef(new Audio(beepSound));

  // Init Data
  useEffect(() => {
    isMountedRef.current = true;
    const init = async () => {
      await fetchInitialData();
    };
    init();
    return () => { isMountedRef.current = false; cleanup(); };
  }, [subjectCode, pertemuan, kelasId]);

  const fetchInitialData = async () => {
    try {
      setLoading(true);
      // Fetch Subject & Class Data
      const [subjRes, classRes] = await Promise.all([
        api.get(`/mata-kuliah/kode/${subjectCode}`),
        api.get(`/kelas-mata-kuliah/${kelasId}`)
      ]);

      setSubjectData(subjRes.data.mataKuliah || subjRes.data);
      setKelasMataKuliahData(classRes.data.kelas_mata_kuliah || classRes.data);

      // Fetch Schedule Date
      const scheduleRes = await api.get(`/kelas-mata-kuliah/${classRes.data.kelas_mata_kuliah?.id || classRes.data.id}/jadwal-pertemuan`);
      const schedule = scheduleRes.data.jadwal_pertemuan.find(s => s.pertemuan === parseInt(pertemuan));
      const date = schedule ? schedule.tanggal : new Date().toISOString().split('T')[0];
      setSelectedDate(date);

      // Fetch Initial Attendance
      await fetchAttendance(classRes.data.kelas_mata_kuliah?.id || classRes.data.id, date);

    } catch (err) {
      console.error(err);
      setError('Gagal memuat data perkuliahan.');
    } finally {
      setLoading(false);
    }
  };

  const fetchAttendance = async (kmkId, date) => {
    if (!kmkId) return;
    try {
      // Get Total Students
      const countRes = await api.get(`/kelas-mata-kuliah/${kelasId}/mahasiswa/count`); // Note: using param kelasId (kmkId)
      const total = countRes.data.total_mahasiswa || 0;

      // Get Attendance List
      const listRes = await api.get('/presensi/list', {
        params: {
          kelas_id: kelasMataKuliahData?.kelas?.id, // Need actual kelas ID
          mata_kuliah_id: kelasMataKuliahData?.mata_kuliah?.id,
          pertemuan,
          tanggal: date
        }
      });

      const present = listRes.data.presensi?.filter(p => p.status_kehadiran === 'Hadir' && p.pertemuan === pertemuan) || [];

      // Deduplicate
      const uniqueMap = new Map();
      present.forEach(p => {
        if (p.mahasiswa?.npm && !uniqueMap.has(p.mahasiswa.npm)) uniqueMap.set(p.mahasiswa.npm, p);
      });
      const uniqueList = Array.from(uniqueMap.values());

      setAttendanceList(uniqueList);
      setStats({
        total,
        hadir: uniqueList.length,
        alpha: Math.max(0, total - uniqueList.length)
      });

    } catch (err) {
      console.error(err);
    }
  };

  const startCamera = async () => {
    try {
      await api.post('/presensi/camera-start');
      setIsScanning(true);
      startCaptureLoop();
    } catch (err) {
      setError('Gagal memulai kamera server.');
    }
  };

  const startCaptureLoop = () => {
    intervalRef.current = setInterval(async () => {
      if (!isScanning || !isMountedRef.current) return;

      try {
        const formData = new FormData();
        formData.append('mata_kuliah_kode', subjectCode);
        formData.append('kelas_id', kelasId); // Param ID
        formData.append('pertemuan', pertemuan);
        formData.append('tanggal', selectedDate);
        formData.append('real_time', 'true');

        const res = await api.post('/presensi/camera-capture-frame', formData, {
          headers: { 'Content-Type': 'multipart/form-data' },
          timeout: 10000
        });

        if (res.data.success) {
          setCameraFrame(res.data.frame_base64);
          if (res.data.faces_detected > 0) {
            handleRecognition(res.data);
          }
        }
      } catch (err) {
        console.error(err);
      }
    }, 200);
  };

  const handleRecognition = async (data) => {
    // Update Recognition Result State
    setRecognitionResult({
      faces: data.faces_detected,
      recognized: data.recognized_faces || [],
      message: data.message
    });

    // Play Sound & Refresh if new attendance
    if (data.successful_attendances?.length > 0) {
      audioRef.current.play().catch(e => console.warn(e));
      await fetchAttendance(kelasMataKuliahData.id, selectedDate);
    }
  };

  const stopCamera = async () => {
    try {
      await api.post('/presensi/camera-stop');
    } catch (e) { }
    cleanup();
  };

  const cleanup = () => {
    setIsScanning(false);
    if (intervalRef.current) clearInterval(intervalRef.current);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-surface-900">Presensi Perkuliahan</h1>
          <p className="text-surface-500 mt-1">
            {subjectData?.nama} • Pertemuan {pertemuan} • {selectedDate}
          </p>
        </div>
        <div className="flex items-center gap-3">
          {!isScanning ? (
            <button onClick={startCamera} className="btn-primary flex items-center">
              <Video className="w-5 h-5 mr-2" /> Mulai Kamera
            </button>
          ) : (
            <button onClick={stopCamera} className="bg-red-600 text-white px-4 py-2 rounded-lg hover:bg-red-700 font-medium flex items-center">
              <Video className="w-5 h-5 mr-2" /> Stop Kamera
            </button>
          )}
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <StatCard
          icon={Users}
          label="Total Mahasiswa"
          value={stats.total}
          color="text-blue-600"
          bgColor="bg-blue-50"
        />
        <StatCard
          icon={UserCheck}
          label="Hadir"
          value={stats.hadir}
          color="text-green-600"
          bgColor="bg-green-50"
        />
        <StatCard
          icon={UserX}
          label="Belum Hadir"
          value={stats.alpha}
          color="text-red-600"
          bgColor="bg-red-50"
        />
      </div>

      {/* Main Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

        {/* Camera Feed */}
        <div className="lg:col-span-2 space-y-6">
          <div className="card aspect-video bg-black flex items-center justify-center relative overflow-hidden p-0">
            {cameraFrame ? (
              <img
                src={`data:image/jpeg;base64,${cameraFrame}`}
                alt="Camera Feed"
                className="w-full h-full object-contain"
              />
            ) : (
              <div className="text-center text-surface-400">
                <Camera className="w-16 h-16 mx-auto mb-4 opacity-50" />
                <p>Kamera belum aktif</p>
              </div>
            )}

            {/* Live Overlay */}
            {recognitionResult?.recognized?.length > 0 && (
              <div className="absolute bottom-4 left-4 right-4 flex gap-2 overflow-x-auto pb-2">
                {recognitionResult.recognized.map((face, idx) => (
                  <div key={idx} className={`flex-shrink-0 bg-white/90 backdrop-blur px-3 py-2 rounded-lg shadow-lg border-l-4 ${face.recognized ? 'border-green-500' : 'border-red-500'}`}>
                    <p className="font-bold text-sm">{face.student?.nama || 'Unknown'}</p>
                    <p className="text-xs text-surface-500">
                      {face.expected_liveness ? 'Real' : 'Spoof?'} • {(face.similarity * 100).toFixed(0)}%
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Sidebar / List */}
        <div className="lg:col-span-1 space-y-6">
          <div className="card h-full flex flex-col">
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-bold text-lg">Kehadiran ({stats.hadir})</h3>
              <RefreshCw className="w-4 h-4 text-surface-400 cursor-pointer hover:text-primary-600" onClick={() => fetchAttendance(kelasMataKuliahData?.id, selectedDate)} />
            </div>

            <div className="flex-1 overflow-y-auto max-h-[500px] space-y-3 pr-2">
              {attendanceList.length === 0 ? (
                <p className="text-center text-surface-500 py-8 text-sm">Belum ada mahasiswa yang hadir</p>
              ) : (
                attendanceList.map((item, idx) => (
                  <div key={idx} className="flex items-center justify-between p-3 bg-surface-50 rounded-lg border border-surface-100">
                    <div>
                      <p className="font-semibold text-sm">{item.mahasiswa?.nama}</p>
                      <p className="text-xs text-surface-500">{item.mahasiswa?.npm}</p>
                    </div>
                    <div className="text-right">
                      <span className="inline-flex items-center px-2 py-1 rounded text-xs font-medium bg-green-100 text-green-700">
                        <CheckCircle2 className="w-3 h-3 mr-1" />
                        {item.waktu_presensi?.split(' ')[1] || 'Hadir'}
                      </span>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PresensiMataKuliah;