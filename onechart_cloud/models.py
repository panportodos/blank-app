"""
한차트클라우드 데이터 모델
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from datetime import datetime


@dataclass
class Patient:
    """환자 정보 모델"""
    patient_id: str
    chart_no: str
    name: str
    birth_date: str
    gender: str
    phone: Optional[str] = None
    address: Optional[str] = None
    registration_no: Optional[str] = None
    email: Optional[str] = None
    blood_type: Optional[str] = None
    allergies: List[str] = field(default_factory=list)
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    extra_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Patient":
        """딕셔너리에서 Patient 객체 생성"""
        return cls(
            patient_id=data.get("patient_id", ""),
            chart_no=data.get("chart_no", ""),
            name=data.get("name", ""),
            birth_date=data.get("birth_date", ""),
            gender=data.get("gender", ""),
            phone=data.get("phone"),
            address=data.get("address"),
            registration_no=data.get("registration_no"),
            email=data.get("email"),
            blood_type=data.get("blood_type"),
            allergies=data.get("allergies", []),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
            extra_data={k: v for k, v in data.items()
                       if k not in cls.__dataclass_fields__}
        )

    def to_dict(self) -> Dict[str, Any]:
        """Patient 객체를 딕셔너리로 변환"""
        result = {
            "patient_id": self.patient_id,
            "chart_no": self.chart_no,
            "name": self.name,
            "birth_date": self.birth_date,
            "gender": self.gender,
            "phone": self.phone,
            "address": self.address,
            "registration_no": self.registration_no,
            "email": self.email,
            "blood_type": self.blood_type,
            "allergies": self.allergies,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
        result.update(self.extra_data)
        return result

    def get_age(self) -> Optional[int]:
        """환자 나이 계산"""
        try:
            birth = datetime.strptime(self.birth_date, "%Y-%m-%d")
            today = datetime.now()
            age = today.year - birth.year
            if (today.month, today.day) < (birth.month, birth.day):
                age -= 1
            return age
        except:
            return None


@dataclass
class MedicalRecord:
    """진료 기록 모델"""
    record_id: str
    patient_id: str
    visit_date: str
    department: str
    doctor_name: str
    chief_complaint: str
    diagnosis: str
    diagnosis_code: Optional[str] = None
    treatment: Optional[str] = None
    notes: Optional[str] = None
    vital_signs: Dict[str, Any] = field(default_factory=dict)
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    extra_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MedicalRecord":
        """딕셔너리에서 MedicalRecord 객체 생성"""
        return cls(
            record_id=data.get("record_id", ""),
            patient_id=data.get("patient_id", ""),
            visit_date=data.get("visit_date", ""),
            department=data.get("department", ""),
            doctor_name=data.get("doctor_name", ""),
            chief_complaint=data.get("chief_complaint", ""),
            diagnosis=data.get("diagnosis", ""),
            diagnosis_code=data.get("diagnosis_code"),
            treatment=data.get("treatment"),
            notes=data.get("notes"),
            vital_signs=data.get("vital_signs", {}),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
            extra_data={k: v for k, v in data.items()
                       if k not in cls.__dataclass_fields__}
        )

    def to_dict(self) -> Dict[str, Any]:
        """MedicalRecord 객체를 딕셔너리로 변환"""
        result = {
            "record_id": self.record_id,
            "patient_id": self.patient_id,
            "visit_date": self.visit_date,
            "department": self.department,
            "doctor_name": self.doctor_name,
            "chief_complaint": self.chief_complaint,
            "diagnosis": self.diagnosis,
            "diagnosis_code": self.diagnosis_code,
            "treatment": self.treatment,
            "notes": self.notes,
            "vital_signs": self.vital_signs,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
        result.update(self.extra_data)
        return result


@dataclass
class Prescription:
    """처방 기록 모델"""
    prescription_id: str
    patient_id: str
    record_id: Optional[str]
    prescription_date: str
    doctor_name: str
    medications: List[Dict[str, Any]] = field(default_factory=list)
    dosage_instructions: Optional[str] = None
    duration_days: Optional[int] = None
    pharmacy_name: Optional[str] = None
    dispensed: bool = False
    dispensed_date: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    extra_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Prescription":
        """딕셔너리에서 Prescription 객체 생성"""
        return cls(
            prescription_id=data.get("prescription_id", ""),
            patient_id=data.get("patient_id", ""),
            record_id=data.get("record_id"),
            prescription_date=data.get("prescription_date", ""),
            doctor_name=data.get("doctor_name", ""),
            medications=data.get("medications", []),
            dosage_instructions=data.get("dosage_instructions"),
            duration_days=data.get("duration_days"),
            pharmacy_name=data.get("pharmacy_name"),
            dispensed=data.get("dispensed", False),
            dispensed_date=data.get("dispensed_date"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
            extra_data={k: v for k, v in data.items()
                       if k not in cls.__dataclass_fields__}
        )

    def to_dict(self) -> Dict[str, Any]:
        """Prescription 객체를 딕셔너리로 변환"""
        result = {
            "prescription_id": self.prescription_id,
            "patient_id": self.patient_id,
            "record_id": self.record_id,
            "prescription_date": self.prescription_date,
            "doctor_name": self.doctor_name,
            "medications": self.medications,
            "dosage_instructions": self.dosage_instructions,
            "duration_days": self.duration_days,
            "pharmacy_name": self.pharmacy_name,
            "dispensed": self.dispensed,
            "dispensed_date": self.dispensed_date,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
        result.update(self.extra_data)
        return result


@dataclass
class LabResult:
    """검사 결과 모델"""
    lab_result_id: str
    patient_id: str
    record_id: Optional[str]
    test_date: str
    test_name: str
    test_code: Optional[str] = None
    result_value: Optional[str] = None
    result_unit: Optional[str] = None
    reference_range: Optional[str] = None
    abnormal_flag: Optional[str] = None
    status: str = "pending"
    lab_name: Optional[str] = None
    technician: Optional[str] = None
    notes: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    extra_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LabResult":
        """딕셔너리에서 LabResult 객체 생성"""
        return cls(
            lab_result_id=data.get("lab_result_id", ""),
            patient_id=data.get("patient_id", ""),
            record_id=data.get("record_id"),
            test_date=data.get("test_date", ""),
            test_name=data.get("test_name", ""),
            test_code=data.get("test_code"),
            result_value=data.get("result_value"),
            result_unit=data.get("result_unit"),
            reference_range=data.get("reference_range"),
            abnormal_flag=data.get("abnormal_flag"),
            status=data.get("status", "pending"),
            lab_name=data.get("lab_name"),
            technician=data.get("technician"),
            notes=data.get("notes"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
            extra_data={k: v for k, v in data.items()
                       if k not in cls.__dataclass_fields__}
        )

    def to_dict(self) -> Dict[str, Any]:
        """LabResult 객체를 딕셔너리로 변환"""
        result = {
            "lab_result_id": self.lab_result_id,
            "patient_id": self.patient_id,
            "record_id": self.record_id,
            "test_date": self.test_date,
            "test_name": self.test_name,
            "test_code": self.test_code,
            "result_value": self.result_value,
            "result_unit": self.result_unit,
            "reference_range": self.reference_range,
            "abnormal_flag": self.abnormal_flag,
            "status": self.status,
            "lab_name": self.lab_name,
            "technician": self.technician,
            "notes": self.notes,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
        result.update(self.extra_data)
        return result

    def is_abnormal(self) -> bool:
        """검사 결과가 비정상인지 확인"""
        return self.abnormal_flag is not None and self.abnormal_flag.upper() in ["H", "L", "A", "ABNORMAL"]
