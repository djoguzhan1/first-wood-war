using UnityEngine;
namespace MEService
{
	public class SysInfo : MonoBehaviourExt
	{
		public static string deviceUniqueIdentifier { get; private set; }

		public static string deviceAccountIdentifier { get; private set; }

		public static string deviceModel { get; private set; }

		public static DeviceType deviceType { get; private set; }

		public static string operatingSystem { get; private set; }

		public static int systemMemorySize { get; private set; }

		public static int processorCount { get; private set; }

		public static string ip { get; private set; }

		public void Awake()
		{
			string empty = string.Empty;
			empty = SystemInfo.deviceUniqueIdentifier;
			init(empty, string.Empty);
		}

		private void init(string uid, string aid)
		{
			deviceUniqueIdentifier = Misc.GenerateHash(uid);
			deviceModel = SystemInfo.deviceModel;
			deviceType = SystemInfo.deviceType;
			operatingSystem = SystemInfo.operatingSystem;
			systemMemorySize = SystemInfo.systemMemorySize;
			processorCount = SystemInfo.processorCount;
			ip = Network.player.ipAddress;
			UpdateAccountID(aid);
		}

		public static void UpdateAccountID(string aid)
		{
			deviceAccountIdentifier = ((!(aid != string.Empty)) ? string.Empty : Misc.GenerateHash(aid));
		}
	}
}
