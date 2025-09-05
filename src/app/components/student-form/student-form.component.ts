import { Component, OnInit, Input, Output, EventEmitter } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';
import { Student, Subject } from '../../models/student.model';
import { StudentService } from '../../services/student.service';

@Component({
  selector: 'app-student-form',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './student-form.component.html',
  styleUrls: ['./student-form.component.css']
})
export class StudentFormComponent implements OnInit {
  @Input() studentId?: number;
  @Input() mode: 'view' | 'edit' | 'add' = 'add';

  @Output() studentSaved: EventEmitter<boolean> = new EventEmitter();
  @Output() formClosed: EventEmitter<void> = new EventEmitter();

  student: Student = {
    id: 0,
    name: '',
    city: '',
    address: '',
    birthDate: '',
    isActive: false,
    subjects: []
  };

  isEditMode = false;
  isViewMode = false;
  cities = ['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix'];

  overallPercentage: number = 0;

  constructor(private studentService: StudentService) {}

  ngOnInit(): void {
    const currentMode = this.mode ?? (this.studentId ? 'edit' : 'add');

    this.isViewMode = currentMode === 'view';
    this.isEditMode = currentMode === 'edit';

    if (this.studentId) {
      this.studentService.getStudentById(this.studentId).subscribe({
        next: studentData => {
          this.student = { ...studentData, subjects: studentData.subjects || [] };

          if (!this.student.subjects || this.student.subjects.length === 0) {
            this.addSubject();
          }

          this.calculateOverallPercentage();
        },
        error: err => console.error('Error loading student:', err)
      });
    } else {
      // New student case
      if (!this.student.subjects || this.student.subjects.length === 0) {
        this.addSubject();
      }
    }
  }

  addSubject(): void {
    this.student.subjects = this.student.subjects || [];
    this.student.subjects.push({ name: '', marks: 0, outOf: 100, percentage: 0 });
  }

  removeSubject(index: number): void {
    this.student.subjects?.splice(index, 1);
    this.calculateOverallPercentage();
  }

  calculatePercentage(subject: Subject): void {
    if (subject.marks > subject.outOf) {
      subject.marks = subject.outOf;
    }
    subject.percentage = subject.outOf > 0
      ? +(subject.marks / subject.outOf * 100).toFixed(2)
      : 0;

    this.calculateOverallPercentage();
  }

  calculateOverallPercentage(): void {
    if (!this.student.subjects || this.student.subjects.length === 0) {
      this.overallPercentage = 0;
      return;
    }
    const totalMarks = this.student.subjects.reduce((sum, s) => sum + s.marks, 0);
    const totalOutOf = this.student.subjects.reduce((sum, s) => sum + s.outOf, 0);
    this.overallPercentage = totalOutOf > 0 ? +(totalMarks / totalOutOf * 100).toFixed(2) : 0;
  }



  onSubmit(): void {
    if (this.isEditMode) {
      this.studentService.updateStudent(this.student).subscribe({
        next: () => {
          this.studentSaved.emit(true);
        },
        error: err => console.error('Error updating student:', err)
      });
    } else {
      this.studentService.addStudent(this.student).subscribe({
        next: () => {
          this.studentSaved.emit(true);
        },
        error: err => console.error('Error adding student:', err)
      });
    }
  }

  onReset(): void {
    if ((this.isEditMode || this.isViewMode) && this.studentId) {
      this.studentService.getStudentById(this.studentId).subscribe({
        next: studentData => {
          this.student = { ...studentData };
          this.student.subjects = this.student.subjects || [];
          if (this.student.subjects.length === 0) {
            this.addSubject();
          }
          this.calculateOverallPercentage();
        },
        error: err => console.error('Error resetting student:', err)
      });
    } else {
      this.student = { 
        id: 0, 
        name: '', 
        city: '', 
        address: '', 
        birthDate: '', 
        isActive: false,
        subjects: [] 
      };
      this.addSubject();
    }
  }

  onCancel(): void {
    this.formClosed.emit(); // 👈 instead of dialogRef.close()
  }

  formatDate(dateString: string): string {
    const options: Intl.DateTimeFormatOptions = { year: 'numeric', month: 'long', day: 'numeric' };
    return new Date(dateString).toLocaleDateString(undefined, options);
  }
}