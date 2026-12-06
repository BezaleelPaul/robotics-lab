// ShelfGuard Rover — Parametric 3D-Printable Chassis (OpenSCAD)
// Units: millimeters

chassis_len = 160;
chassis_wid = 120;
plate_thick = 4;
corner_r    = 10;
wheel_slot_l = 42;
wheel_slot_w = 18;
mount_hole_d = 3.2; // M3 clearance

module rounded_plate(l, w, h, r) {
    linear_extrude(height = h)
        offset(r = r)
            square([l - 2*r, w - 2*r], center = true);
}

module shelfguard_chassis() {
    difference() {
        union() {
            rounded_plate(chassis_len, chassis_wid, plate_thick, corner_r);
            // Front ultrasonic sensor bumper lip
            translate([chassis_len/2 - 6, 0, plate_thick])
                cube([8, 48, 18], center = true);
        }

        // Left & right wheel cutouts
        for (side = [-1, 1]) {
            translate([-20, side * (chassis_wid/2 - wheel_slot_w/2 + 1), -1])
                cube([wheel_slot_l, wheel_slot_w, plate_thick + 2], center = true);
        }

        // ESP32 standoffs (M3)
        for (dx = [-22, 22], dy = [-14, 14]) {
            translate([dx, dy, -1])
                cylinder(d = mount_hole_d, h = plate_thick + 2, $fn = 24);
        }

        // HC-SR04 transducer holes
        for (dy = [-13, 13]) {
            translate([chassis_len/2 - 6, dy, plate_thick + 9])
                rotate([0, 90, 0])
                    cylinder(d = 16.5, h = 12, center = true, $fn = 32);
        }
    }
}

shelfguard_chassis();
