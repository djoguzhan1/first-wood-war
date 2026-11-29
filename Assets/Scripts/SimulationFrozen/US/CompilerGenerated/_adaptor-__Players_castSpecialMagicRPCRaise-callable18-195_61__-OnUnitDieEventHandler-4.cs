using System;
using UnityEngine;
namespace CompilerGenerated
{
	[Serializable]
	internal sealed class _0024adaptor_0024__Players_castSpecialMagicRPCRaise_0024callable18_0024195_61___0024OnUnitDieEventHandler_00244
	{
		protected __Players_castSpecialMagicRPCRaise_0024callable18_0024195_61__ _0024from;

		public _0024adaptor_0024__Players_castSpecialMagicRPCRaise_0024callable18_0024195_61___0024OnUnitDieEventHandler_00244(__Players_castSpecialMagicRPCRaise_0024callable18_0024195_61__ from)
		{
			_0024from = from;
		}

		public void Invoke(int ownerId, int killerId, Component unitCommon)
		{
			_0024from(ownerId, killerId);
		}

		public static GlobalEventsExt.OnUnitDieEventHandler Adapt(__Players_castSpecialMagicRPCRaise_0024callable18_0024195_61__ from)
		{
			return new _0024adaptor_0024__Players_castSpecialMagicRPCRaise_0024callable18_0024195_61___0024OnUnitDieEventHandler_00244(from).Invoke;
		}
	}
}
