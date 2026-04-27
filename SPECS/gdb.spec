%global build_minimal_gdb 1

Name:           gdb
Version:        16.2
Release:        1%{?dist}
Summary:        GNU Debugger
Summary(ru):    Отладчик GNU

License:        GPL-2.0-or-later
URL:            http://www.gnu.org/software/%{name}
Source0:        https://ftp.gnu.org/gnu/gdb/%{name}-%{version}.tar.xz
Source1:        gdbinit

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildRequires:  expat-devel
BuildRequires:  ncurses-devel
BuildRequires:  python3-devel
BuildRequires:  python3-libs
BuildRequires:  texinfo
BuildRequires:  xz-devel
BuildRequires:  zlib-devel
%if 0%{?with_check}
BuildRequires:  dejagnu
BuildRequires:  systemtap-sdt-devel
%endif

Requires:       expat
Requires:       ncurses
Requires:       python3
Requires:       xz-libs
Requires:       zlib
Requires:       %{name}-minimal = %{version}-%{release}

Provides:       gdb-doc = %{version}-%{release}
Provides:       gdb-gdbserver = %{version}-%{release}

%description
GDB (GNU Debugger) is a powerful debugger for programs written in languages
such as C, C++, Fortran and others. It allows developers to inspect program
state, set breakpoints, step through code, examine and modify variables, and
analyze crashes. GDB is widely used as the standard debugger on Unix-like
systems.

%description -l ru
GDB (GNU Debugger) — мощный отладчик для программ на C, C++, Fortran и других
языках. Он позволяет анализировать состояние программы, устанавливать точки
останова, выполнять код пошагово, просматривать и изменять значения переменных и
разбирать аварийные завершения. GDB является стандартным инструментом отладки во
многих Unix-подобных системах.

%if 0%{?build_minimal_gdb}
%package        minimal
Summary:        Minimal version of the GDB debugger
Summary(ru):    Минимальная версия отладчика GDB
Conflicts:      %{name} < 15.1-1%{?dist}

%description -n %{name}-minimal
A minimal build of GDB containing only core debugging functionality.

%description -l ru -n %{name}-minimal
Минимальная сборка GDB, содержащая только основные функции для отладки программ.
%endif

%prep
%autosetup

%build
mkdir -p build
pushd build
sh ../configure \
  --host=%{_host} \
  --build=%{_build} \
  --prefix=%{_prefix} \
  --with-system-gdbinit=%{_sysconfdir}/gdbinit \
  --with-python=%{python3} \
  --with-system-zlib
%make_build
popd

%if 0%{?build_minimal_gdb}
mkdir -p minimal-build
pushd minimal-build
sh ../configure \
  --host=%{_host} \
  --build=%{_build} \
  --prefix=%{_prefix} \
  --without-babeltrace \
  --without-expat \
  --disable-tui \
  --without-python \
  --without-guile \
  --disable-inprocess-agent \
  --without-intel-pt \
  --disable-unit-tests \
  --disable-source-highlight \
  --with-system-zlib
%make_build
popd
%endif

%install
pushd build
%make_install %{?_smp_mflags}

rm -f %{buildroot}%{_infodir}/dir

# RU: Удаляем файлы, конфликтующие с binutils, как в исходном spec.
# EN: Remove files that conflict with binutils, as in the original spec.
rm -f %{buildroot}%{_includedir}/ansidecl.h \
      %{buildroot}%{_includedir}/bfd.h \
      %{buildroot}%{_includedir}/bfdlink.h \
      %{buildroot}%{_includedir}/dis-asm.h \
      %{buildroot}%{_libdir}/libbfd.a \
      %{buildroot}%{_libdir}/libopcodes.a
popd

%if 0%{?build_minimal_gdb}
mkdir -p %{buildroot}/minimal-%{name}
pushd minimal-build
%make_install DESTDIR=%{buildroot}/minimal-%{name} %{?_smp_mflags}

rm -rfv %{buildroot}/minimal-%{name}%{_prefix}/{include,lib*,share} \
       %{buildroot}/minimal-%{name}%{_bindir}/{gcore,gdbserver,gstack,%{name}-add-index,pstack,run}

mv %{buildroot}/minimal-%{name}%{_bindir}/%{name} %{buildroot}%{_bindir}/%{name}.minimal
popd
%endif

%find_lang %{name} --all-name %{name}.lang
install -d %{buildroot}%{_sysconfdir}/gdbinit.d
install -m 0644 %{SOURCE1} %{buildroot}%{_sysconfdir}/gdbinit

%if 0%{?with_check}
%check
%make_build check || tail %{name}/testsuite/%{name}.sum | grep "# of unexpected failures"
%endif

%files -f %{name}.lang
%exclude %{_datadir}/locale
%exclude %{_includedir}/*.h
%{_includedir}/%{name}/*.h
%attr(0755,root,root) %{_libdir}/*.so
%{_infodir}/*.gz
%{_datadir}/%{name}/python/*
%{_datadir}/%{name}/syscalls/*
%{_datadir}/%{name}/system-gdbinit/*
%{_bindir}/*
%exclude %{_bindir}/%{name}.minimal
%exclude %{_bindir}/%{name}-add-index
%{_mandir}/*/*
%config(noreplace) %{_sysconfdir}/gdbinit
%dir %{_sysconfdir}/gdbinit.d
%{_datadir}/%{name}/guile/*
%{_libdir}/libctf.a
%{_libdir}/libctf-nobfd.a
%{_libdir}/libsframe.a

%if 0%{?build_minimal_gdb}
%files -n %{name}-minimal
%{_bindir}/%{name}.minimal
%{_bindir}/%{name}-add-index
%endif

%changelog
* Fri Jan 09 2026 NiceOS Team <niceos@ncsgp.ru> - 16.2-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
