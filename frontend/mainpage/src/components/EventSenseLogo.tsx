import logoImage from '../assets/c3437a113d3369e30bfcd9e0470c5954aba32119.png'

export const EventSenseLogo = ({ size = 32 }: { size?: number }) => {
  return (
    <img
      src={logoImage}
      alt="Event Sense Logo"
      width={size}
      height={size}
      className="object-contain"
    />
  );
};
