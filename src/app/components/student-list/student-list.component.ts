import { Component, OnInit } from '@angular/core';
import { RouterLink } from '@angular/router';
import { Student } from '../../models/student.model';
import { StudentService } from '../../services/student.service';
import { CommonModule } from '@angular/common';
import { StudentFormComponent } from '../student-form/student-form.component';

@Component({
  selector: 'app-student-list',
  standalone: true,
  imports: [CommonModule, RouterLink, StudentFormComponent],
  templateUrl: './student-list.component.html',
  styleUrls: ['./student-list.component.css']
})
export class StudentListComponent implements OnInit {
  students: Student[] = [];

  // Popup state
  isFormOpen = false;
  selectedStudentId?: number;
  formMode: 'view' | 'edit' | 'add' = 'add';

  // Maximize/Restore state
  isMaximized = false;

  constructor(private studentService: StudentService) {}

  ngOnInit(): void {
    this.loadStudents();
  }

  loadStudents(): void {
    this.studentService.getAllStudents().subscribe({
      next: students => {
        this.students = students.map(s => ({
          id: s.id,
          name: s.name,
          city: s.city,
          address: s.address,
          birthDate: s.birthDate,
          isActive: s.isActive
        }));
      },
      error: err => console.error(err)
    });
  }

  // Open popup form
  openForm(mode: 'view' | 'edit' | 'add', id?: number) {
    this.isFormOpen = true;
    this.formMode = mode;
    this.selectedStudentId = id;
    this.isMaximized = false; // reset to original size when opening
  }

  // Close popup form
  closeForm() {
    this.isFormOpen = false;
    this.selectedStudentId = undefined;
    this.isMaximized = false;
  }

  // Toggle maximize/restore
  toggleMaximize() {
    this.isMaximized = !this.isMaximized;
  }

  // Reload students after save
  reloadStudents() {
    this.closeForm();
    this.loadStudents();
  }

  deleteStudent(id: number): void {
    if (confirm('Are you sure you want to delete this student record?')) {
      this.studentService.deleteStudent(id).subscribe({
        next: () => this.loadStudents(),
        error: error => console.error('Error deleting student:', error)
      });
    }
  }

  formatDate(dateString: string): string {
    const options: Intl.DateTimeFormatOptions = { year: 'numeric', month: 'long', day: 'numeric' };
    return new Date(dateString).toLocaleDateString(undefined, options);
  }
}
