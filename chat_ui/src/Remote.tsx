import { type ReactNode, useEffect, useId, useRef, useState } from "react";
import { dayOf, lastUsed, timeLeft } from "./format";
import { Qr } from "./Qr";
import type { Device, PairingCode, Remote } from "./types";
import { type News, useRemote } from "./useRemote";

/** The desktop's dialog that lets a phone or laptop open the chat: the switch, the way there, and the paired devices. */
export function RemoteDialog({ onClosed }: { onClosed: () => void }) {
  const { remote, devices, problem, failed, news, turn, startup, remove, addDevice } = useRemote();
  const dialog = useRef<HTMLDialogElement>(null);
  const headingId = useId();
  useEffect(() => { if (!dialog.current!.open) dialog.current!.showModal(); }, []);

  return (
    <dialog className="dialog" ref={dialog} aria-labelledby={headingId} onClose={onClosed}>
      <div className="dialog-inside">
        <div className="dialog-head">
          <h2 className="dialog-heading" id={headingId}>Phone and laptop</h2>
          <button type="button" className="button" onClick={() => dialog.current?.close()}>Close</button>
        </div>
        <div className="dialog-body remote">
          {problem && <p className="problem" role="alert">{problem}</p>}
          {!remote && !problem && <p className="muted" role="status">Checking.</p>}
          {remote && (
            <>
              <div className="remote-part">
                <Switch on={remote.wanted} onTurn={turn}>Open the chat on phone and laptop</Switch>
                <State remote={remote} />
                {failed && failed !== problem && <p className="problem" role="alert">{failed}</p>}
              </div>
              {remote.state === "on" && remote.address && (
                <>
                  <Way address={remote.address} />
                  <AddDevice code={remote.code} news={news} onNew={addDevice} />
                </>
              )}
              <Devices devices={devices} onRemove={remove} />
              {(remote.key_expires || remote.starts_with_windows !== null) && (
                <div className="remote-part">
                  {remote.starts_with_windows !== null && (
                    <Switch on={remote.starts_with_windows} onTurn={startup}>Start with Windows</Switch>
                  )}
                  {remote.key_expires && (
                    <p className="muted">Tailscale asks this PC to sign in again on {dayOf(remote.key_expires)}.</p>
                  )}
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </dialog>
  );
}

function Switch({ on, onTurn, children }: { on: boolean; onTurn: (on: boolean) => void; children: ReactNode }) {
  return (
    <button type="button" className="switch" role="switch" aria-checked={on} onClick={() => onTurn(!on)}>
      <span>{children}</span>
      <span className="switch-track" aria-hidden="true"><span className="switch-knob" /></span>
    </button>
  );
}

function State({ remote: { state, message } }: { remote: Remote }) {
  if (state === "problem") {
    return (
      <div className="problem" role="alert">
        <p>{message ? withLinks(message) : "It could not be turned on."}</p>
      </div>
    );
  }
  const said = (
    <p role="status" className={state === "on" ? "good" : state === "starting" ? "working" : "muted"}>
      {state === "on" ? "On. Your paired devices can open the chat." : state === "starting" ? "Turning on."
        : "Off. The chat opens only on this PC."}
    </p>
  );
  return state === "on" && message ? <>{said}<p className="problem" role="alert">{withLinks(message)}</p></> : said;
}

/** Tailscale's own pages can be opened from a message. No other address becomes a link. */
const withLinks = (text: string) => text.split(/(https:\/\/(?:login\.)?tailscale\.com\/[^\s]*[^\s.,;:!?)"'])/).map((part, at) =>
  (at % 2 === 1 ? <a key={at} href={part} target="_blank" rel="noreferrer">{part}</a> : part));

function Way({ address }: { address: string }) {
  return (
    <section className="remote-part" aria-labelledby="remote-way">
      <h3 id="remote-way" className="remote-heading">Address</h3>
      <div className="remote-way">
        <Qr text={address} label="QR code of the address" />
        <div className="remote-way-text">
          <p>Scan this with your phone, or type the address on your laptop. Tailscale has to be on there.</p>
          <p className="muted">The first time can take half a minute.</p>
          <p className="remote-address">{address}</p>
        </div>
      </div>
    </section>
  );
}

function AddDevice({ code, news, onNew }: { code: PairingCode | null; news: News | null; onNew: () => void }) {
  return (
    <section className="remote-part" aria-label="Add a device">
      {code && (
        <div className="summary remote-code">
          <p>Type this code on the page that opens there.</p>
          <p className="remote-code-letters" aria-hidden="true">{code.code}</p>
          <TimeLeft until={code.expires_at} />
        </div>
      )}
      {/* There from the start, so a screen reader says what comes into it. */}
      <p role="status" className={code || !news ? "for-screen-readers" : news.good ? "good" : "next"}>
        {code ? `The code is ${spelled(code.code)}.` : news?.text}
      </p>
      <div className="actions">
        <button type="button" className={code ? "button" : "button is-main"} onClick={onNew}>
          {code ? "Make a new code" : "Add a device"}
        </button>
      </div>
    </section>
  );
}

/** "A B C D, E F G H" */
const spelled = (code: string) => code.split("-").map((group) => [...group].join(" ")).join(", ");

function TimeLeft({ until }: { until: string }) {
  const [now, setNow] = useState(Date.now);
  useEffect(() => {
    setNow(Date.now());
    const timer = window.setInterval(() => setNow(Date.now()), 1_000);
    return () => window.clearInterval(timer);
  }, [until]);
  return <p className="muted remote-time" role="timer">{timeLeft(Date.parse(until) - now)} left</p>;
}

function Devices({ devices, onRemove }: { devices: Device[]; onRemove: (id: string) => Promise<boolean> }) {
  const heading = useRef<HTMLHeadingElement>(null);
  return (
    <section className="remote-part" aria-labelledby="remote-devices">
      <h3 id="remote-devices" className="remote-heading" ref={heading} tabIndex={-1}>Devices</h3>
      <ul className="device-list">
        {devices.map((device) => (
          <DeviceRow key={device.id} device={device} onRemove={async () => {
            heading.current?.focus(); // the row is about to go, and the keyboard's place with it
            await onRemove(device.id);
          }} />
        ))}
      </ul>
    </section>
  );
}

function DeviceRow({ device, onRemove }: { device: Device; onRemove: () => void }) {
  const { name, this_device: isThis, last_seen } = device;
  const [asking, setAsking] = useState(false);
  const button = useRef<HTMLButtonElement>(null);
  return (
    <li className="device">
      <div className="device-line">
        <div className="device-about">
          <p><strong>{name}</strong></p>
          {isThis && <p className="good">This browser</p>}
          <p className="muted">{lastUsed(last_seen)}</p>
        </div>
        <button type="button" className="button" ref={button} aria-label={`Remove ${name}`} aria-expanded={asking}
          onClick={() => setAsking(!asking)}>Remove</button>
      </div>
      {asking && (
        <div className="confirm" role="group" aria-label={`Remove ${name}`}>
          <p>{isThis ? "Remove this browser? You then have to start the chat from its shortcut again."
            : `Remove ${name}? It has to be paired again to open the chat.`}</p>
          <div className="actions">
            <button type="button" className="button" onClick={() => { setAsking(false); onRemove(); }}>Remove</button>
            <button type="button" className="button" autoFocus onClick={() => { setAsking(false); button.current?.focus(); }}>Cancel</button>
          </div>
        </div>
      )}
    </li>
  );
}
