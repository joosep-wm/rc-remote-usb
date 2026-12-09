#![no_std]
#![no_main]

use embassy_executor::Spawner;
use embassy_rp::bind_interrupts;
use embassy_rp::peripherals::USB;
use embassy_rp::usb::{Driver, InterruptHandler};
use embassy_time::{Duration, Ticker};
use embassy_usb::class::cdc_acm::{self, CdcAcmClass};
use embassy_usb::class::hid::{self, HidBootProtocol, HidSubclass, HidWriter};
use embassy_usb::{Builder, UsbDevice};
use panic_halt as _;
use static_cell::StaticCell;

bind_interrupts!(struct Irqs {
    USBCTRL_IRQ => InterruptHandler<USB>;
});

const HID_REPORT_SIZE: usize = 5;

#[rustfmt::skip]
const HID_REPORT_DESCRIPTOR: &[u8] = &[
    0x05, 0x01,       // Usage Page (Generic Desktop)
    0x09, 0x05,       // Usage (Gamepad)
    0xA1, 0x01,       // Collection (Application)
    0x09, 0x30,       //   Usage (X)
    0x09, 0x31,       //   Usage (Y)
    0x16, 0x00, 0x80, //   Logical Minimum (-32768)
    0x26, 0xFF, 0x7F, //   Logical Maximum (32767)
    0x75, 0x10,       //   Report Size (16)
    0x95, 0x02,       //   Report Count (2)
    0x81, 0x02,       //   Input (Data, Variable, Absolute)
    0x05, 0x09,       //   Usage Page (Button)
    0x19, 0x01,       //   Usage Minimum (Button 1)
    0x29, 0x04,       //   Usage Maximum (Button 4)
    0x15, 0x00,       //   Logical Minimum (0)
    0x25, 0x01,       //   Logical Maximum (1)
    0x75, 0x01,       //   Report Size (1)
    0x95, 0x04,       //   Report Count (4)
    0x81, 0x02,       //   Input (Data, Variable, Absolute)
    0x75, 0x04,       //   Report Size (4)
    0x95, 0x01,       //   Report Count (1)
    0x81, 0x03,       //   Input (Constant)
    0xC0,             // End Collection
];

#[embassy_executor::main]
async fn main(spawner: Spawner) {
    let p = embassy_rp::init(Default::default());
    let driver = Driver::new(p.USB, Irqs);

    let mut config = embassy_usb::Config::new(0x1209, 0x0001);
    config.manufacturer = Some("rc-remote-proj");
    config.product = Some("RC Remote");

    static CONFIG_DESCRIPTOR: StaticCell<[u8; 256]> = StaticCell::new();
    static BOS_DESCRIPTOR: StaticCell<[u8; 256]> = StaticCell::new();
    static CONTROL_BUF: StaticCell<[u8; 64]> = StaticCell::new();
    let mut builder = Builder::new(
        driver,
        config,
        CONFIG_DESCRIPTOR.init([0; 256]),
        BOS_DESCRIPTOR.init([0; 256]),
        &mut [],
        CONTROL_BUF.init([0; 64]),
    );

    static HID_STATE: StaticCell<hid::State> = StaticCell::new();
    let hid_config = hid::Config {
        report_descriptor: HID_REPORT_DESCRIPTOR,
        request_handler: None,
        poll_ms: 10,
        max_packet_size: 8,
        hid_subclass: HidSubclass::No,
        hid_boot_protocol: HidBootProtocol::None,
    };
    let hid_writer = HidWriter::new(&mut builder, HID_STATE.init(hid::State::new()), hid_config);

    static CDC_STATE: StaticCell<cdc_acm::State> = StaticCell::new();
    let cdc = CdcAcmClass::new(&mut builder, CDC_STATE.init(cdc_acm::State::new()), 64);

    spawner.spawn(usb_task(builder.build()).unwrap());
    spawner.spawn(hid_task(hid_writer).unwrap());
    spawner.spawn(cdc_task(cdc).unwrap());
}

#[embassy_executor::task]
async fn usb_task(mut usb: UsbDevice<'static, Driver<'static, USB>>) {
    usb.run().await;
}

#[embassy_executor::task]
async fn hid_task(mut writer: HidWriter<'static, Driver<'static, USB>, HID_REPORT_SIZE>) {
    let steering: i16 = 0;
    let throttle: i16 = 0;
    let buttons: u8 = 0;

    let mut ticker = Ticker::every(Duration::from_millis(10));
    loop {
        let mut report = [0u8; HID_REPORT_SIZE];
        report[0..2].copy_from_slice(&steering.to_le_bytes());
        report[2..4].copy_from_slice(&throttle.to_le_bytes());
        report[4] = buttons;
        writer.write(&report).await.unwrap();
        ticker.next().await;
    }
}

#[embassy_executor::task]
async fn cdc_task(mut cdc: CdcAcmClass<'static, Driver<'static, USB>>) {
    let mut buf = [0u8; 64];
    loop {
        let n = cdc.read_packet(&mut buf).await.unwrap();
        cdc.write_packet(&buf[..n]).await.unwrap();
    }
}
