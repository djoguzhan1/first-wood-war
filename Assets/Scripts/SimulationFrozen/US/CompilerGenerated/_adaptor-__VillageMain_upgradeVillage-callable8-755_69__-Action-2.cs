using System;
using MEService;
namespace CompilerGenerated
{
	[Serializable]
	internal sealed class _0024adaptor_0024__VillageMain_upgradeVillage_0024callable8_0024755_69___0024Action_00242
	{
		protected __VillageMain_upgradeVillage_0024callable8_0024755_69__ _0024from;

		public _0024adaptor_0024__VillageMain_upgradeVillage_0024callable8_0024755_69___0024Action_00242(__VillageMain_upgradeVillage_0024callable8_0024755_69__ from)
		{
			_0024from = from;
		}

		public void Invoke(WWW.ResponseState state, User user)
		{
			_0024from();
		}

		public static Action<WWW.ResponseState, User> Adapt(__VillageMain_upgradeVillage_0024callable8_0024755_69__ from)
		{
			return new _0024adaptor_0024__VillageMain_upgradeVillage_0024callable8_0024755_69___0024Action_00242(from).Invoke;
		}
	}
}
